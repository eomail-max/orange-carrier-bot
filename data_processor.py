import asyncio
from concurrent.futures import ThreadPoolExecutor
from orange_carrier_api import OrangeCarrierAPI
from prefix_generator import PrefixGenerator

class DataProcessor:
    def __init__(self, session_cookies, csrf_token):
        self.session_cookies = session_cookies
        self.csrf_token = csrf_token
        self.api = OrangeCarrierAPI(session_cookies, csrf_token)
        self.prefix_generator = PrefixGenerator()


    async def process_prefixes_in_parallel(self, filter_type):
        all_prefixes = self.prefix_generator.generate_prefixes()
        
        # Divide prefixes into chunks for parallel processing
        chunk_size = 100 # Process 100 prefixes at a time
        prefix_chunks = [all_prefixes[i:i + chunk_size] for i in range(0, len(all_prefixes), chunk_size)]

        tasks = [self.api.fetch_live_tracking_data(chunk, filter_type) for chunk in prefix_chunks]
        raw_results = await asyncio.gather(*tasks)

        # Process raw_results to extract and filter data as per user's request
        # The user wants: [COUNTRY] MOBILE [PREFIX], with live hits, CLI count, and Last hit (minutes ago).
        # This parsing logic will depend heavily on the actual structure of the data returned by Orange Carrier API.
        processed_data = []
        for res in raw_results:
            if res and isinstance(res, dict) and 'data' in res: # Assuming 'data' key holds the relevant list
                for item in res['data']:
                    # Example parsing, adjust keys based on actual API response
                    country = item.get('country', 'N/A')
                    mobile_prefix = item.get('prefix', 'N/A')
                    live_hits = item.get('live_hits', 0)
                    cli_count = item.get('cli_count', 0)
                    last_hit_minutes_ago = item.get('last_hit_minutes_ago', 'N/A')
                    
                    processed_data.append({
                        'country': country,
                        'prefix': mobile_prefix,
                        'live_hits': live_hits,
                        'cli_count': cli_count,
                        'last_hit_minutes_ago': last_hit_minutes_ago
                    })
        
        # Filter and sort based on live_hits for Top N results
        processed_data.sort(key=lambda x: x.get('live_hits', 0), reverse=True)

        # Apply filter_type (Top 10, Top 20, Top 50)
        if "Top 10" in filter_type: 
            return processed_data[:10]
        elif "Top 20" in filter_type:
            return processed_data[:20]
        elif "Top 50" in filter_type:
            return processed_data[:50]
        else:
            return processed_data # Return all if no specific filter

    async def close(self):
        await self.api.close_client()


if __name__ == "__main__":
    async def test_processor():
        # Mock session_cookies and csrf_token for testing
        mock_cookies = [{
            'name': 'session',
            'value': 'mock_session_id',
            'domain': '.orangecarrier.com',
            'path': '/',
            'expires': -1,
            'size': 10,
            'httpOnly': True,
            'secure': True,
            'sameSite': 'Lax'
        }]
        mock_csrf_token = "mock_csrf_token_value"

        processor = DataProcessor(mock_cookies, mock_csrf_token)
        print("Generating prefixes...")
        # This will call the actual API, so it needs valid credentials for a real test.
        # For now, it will likely fail without a real login.
        print("Processing data for Top 10 (15 Min)...")
        top_10_data = await processor.process_prefixes_in_parallel("Top 10 (15 Min)")
        print("Top 10 Data:", top_10_data)
        await processor.close()

    asyncio.run(test_processor())

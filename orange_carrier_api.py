import httpx
from bs4 import BeautifulSoup
import json

class OrangeCarrierAPI:
    def __init__(self, session_cookies, csrf_token):
        self.session_cookies = session_cookies
        self.csrf_token = csrf_token
        self.client = httpx.AsyncClient()

    async def fetch_live_tracking_data(self, prefix_codes, filter_type):
        url = "https://www.orangecarrier.com/services/cli/access/get"
        headers = {
            "X-CSRF-TOKEN": self.csrf_token,
            "Content-Type": "application/json",
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36",
            "Accept": "application/json, text/javascript, */*; q=0.01",
            "X-Requested-With": "XMLHttpRequest",
            "Referer": "https://www.orangecarrier.com/services/cli/access", # Adjust if needed
        }

        # Convert playwright cookies to httpx format
        cookies = {cookie["name"]: cookie["value"] for cookie in self.session_cookies}

        # The payload structure needs to be accurate based on how Orange Carrier expects it.
        # This is a placeholder and might need adjustment after inspecting network requests.
        payload = {
            "prefix_codes": prefix_codes, # List of prefix codes to search
            "filter_type": filter_type,   # e.g., "Top 10 (15 Min)", "Top 20 (30 Min)", "Top 50 (60 Min)"
            # Add any other required parameters for the POST request
        }

        try:
            response = await self.client.post(url, headers=headers, cookies=cookies, json=payload, timeout=30)
            response.raise_for_status() # Raise an exception for 4xx or 5xx status codes
            
            # Orange Carrier mentioned generating a table, so it might return HTML or JSON.
            # Assuming it returns JSON with HTML content inside, or direct JSON data.
            data = response.json()
            
            # If the data contains an HTML table, use BeautifulSoup to parse it.
            # Example: if 'html_table' in data and data['html_table']:
            #    soup = BeautifulSoup(data['html_table'], 'html.parser')
            #    # Parse soup to extract relevant data
            #    return parsed_data

            # For now, let's assume it returns structured JSON directly.
            return data

        except httpx.HTTPStatusError as e:
            print(f"HTTP error occurred: {e.response.status_code} - {e.response.text}")
            return None
        except httpx.RequestError as e:
            print(f"An error occurred while requesting {e.request.url!r}: {e}")
            return None
        except json.JSONDecodeError:
            print("Failed to decode JSON response. Response was not valid JSON.")
            print(f"Response content: {response.text}")
            return None
        except Exception as e:
            print(f"An unexpected error occurred: {e}")
            return None

    async def close_client(self):
        await self.client.aclose()

# Example usage (for testing purposes)
async def main():
    # These would come from PlaywrightHandler after successful login
    mock_cookies = [{'name': 'session', 'value': 'mock_session_id', 'domain': '.orangecarrier.com', 'path': '/', 'expires': -1, 'size': 10, 'httpOnly': True, 'secure': True, 'sameSite': 'Lax'}]
    mock_csrf_token = "mock_csrf_token_value"

    api = OrangeCarrierAPI(mock_cookies, mock_csrf_token)
    
    # Example prefix codes and filter type
    test_prefix_codes = ["441", "442", "880"]
    test_filter_type = "Top 10 (15 Min)"

    data = await api.fetch_live_tracking_data(test_prefix_codes, test_filter_type)
    if data:
        print("Fetched data:", data)
    else:
        print("Failed to fetch data.")
    
    await api.close_client()

if __name__ == "__main__":
    import asyncio
    asyncio.run(main())

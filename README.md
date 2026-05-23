# Orange Carrier Live Tracking Telegram Bot

## Project Overview
This project aims to develop a Telegram bot that provides real-time live tracking data from the Orange Carrier Portal. The bot will autonomously log in to the portal, bypass reCAPTCHA v3, scrape data, and present it to the user via Telegram with filtering options.

## Key Features
- **Automated Login**: Headless browser login to Orange Carrier Portal using Playwright.
- **reCAPTCHA Bypass**: Dynamic JavaScript token generation to bypass Invisible reCAPTCHA v3.
- **Session Management**: Extract and reuse cookies and CSRF tokens for efficient data retrieval without repeated logins.
- **Data Scraping**: Fetch real-time mobile route and country range data from the secure internal API endpoint.
- **Prefix Generation**: Generate a matrix of 10,000 unique prefix codes for comprehensive data searching.
- **Telegram Interface**: User-friendly interface with buttons for filtering data (Top 10, Top 20, Top 50).
- **24/7 Hosting**: Deployment on Railway for continuous operation.

## Architecture Design
The bot will consist of several interconnected modules:

1.  **`config.py`**: Handles loading sensitive information like Orange Carrier credentials and Telegram Bot Token from environment variables or a secure configuration file.
2.  **`playwright_handler.py`**: Encapsulates all Playwright-related browser automation tasks, including:
    - Launching a headless Chromium browser.
    - Navigating to the login page.
    - Executing JavaScript for reCAPTCHA token generation.
    - Submitting login credentials.
    - Extracting session cookies and CSRF tokens.
    - Closing the browser after session establishment.
3.  **`orange_carrier_api.py`**: Manages API interactions with the Orange Carrier Portal using the extracted session information. This module will:
    - Construct and send POST requests to `https://www.orangecarrier.com/services/cli/access/get`.
    - Parse the JSON response to extract the live tracking table data.
    - Use `BeautifulSoup` (if HTML parsing is needed for the table) or direct JSON parsing.
4.  **`prefix_generator.py`**: Generates the 10,000 unique prefix codes based on core prefix vectors and sub-codes. This will involve a double loop to create combinations.
5.  **`data_processor.py`**: Filters and processes the scraped data based on user requests (Top 10, Top 20, Top 50 hits within specified timeframes). This module will also handle parallel processing for searching the large prefix matrix.
6.  **`telegram_bot.py`**: The main entry point for the Telegram bot. It will:
    - Initialize the `python-telegram-bot` library.
    - Handle `/start` command and other user inputs.
    - Define inline keyboard buttons for filtering.
    - Call `data_processor.py` to get the requested data.
    - Format and send the results back to the user.
7.  **`main.py`**: Orchestrates the entire application, initializing modules and starting the Telegram bot polling.

## Deployment Strategy (Railway)
- The bot will be deployed on Railway, leveraging its continuous deployment capabilities from a GitHub repository.
- Environment variables will be used to securely store credentials (Orange Carrier email/password, Telegram Bot Token).
- The Playwright browser engine will run in headless mode within the Railway environment.

## Setup and Installation
(To be filled after initial development)

## Usage
(To be filled after deployment)

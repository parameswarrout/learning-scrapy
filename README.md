# Advanced Scrapy Web Scraping Project

This is a comprehensive, production-ready web scraping framework built with Scrapy, designed to handle complex crawling scenarios with features like browser automation, intelligent proxy rotation, anti-detection mechanisms, and robust data processing pipelines.

## 🧩 Table of Contents

- [Project Overview](#project-overview)
- [Architecture & Components](#architecture--components)
- [Setup & Installation](#setup--installation)
- [Configuration](#configuration)
- [Built-in Spiders](#built-in-spiders)
- [Advanced Features](#advanced-features)
- [Middleware Modules](#middleware-modules)
- [Data Processing Pipelines](#data-processing-pipelines)
- [How to Use](#how-to-use)
- [Logging System](#logging-system)
- [Project Structure](#project-structure)
- [Best Practices](#best-practices)

## 📖 Project Overview

This Scrapy project is designed to crawl and extract data from websites efficiently while avoiding detection, handling dynamic content, and managing large-scale scraping operations. It incorporates several advanced techniques including:

- **Browser Automation**: Integration with both Selenium and Playwright for JavaScript-heavy sites
- **Proxy Rotation**: Intelligent proxy management with multiple provider support
- **Anti-Detection**: User agent rotation, CAPTCHA detection, and rate limiting
- **Data Cleaning**: Automated data normalization and validation pipelines
- **Scalable Architecture**: Designed for production environments with error handling and logging

The project currently includes a sample spider that scrapes books from "Books to Scrape", extracting data such as titles, prices, descriptions, availability, and reviews.

## 🏗️ Architecture & Components

### Core Components

1. **Spiders**: Define how to crawl websites and extract structured data
2. **Middlewares**: Handle request/response processing, browser automation, and proxy management
3. **Items**: Define the structure of scraped data
4. **Pipelines**: Process and clean scraped data before storage
5. **Settings**: Configure global behavior of the scraping engine

### Technology Stack

- **Python 3.x**: Primary programming language
- **Scrapy**: Web crawling framework
- **Selenium**: Browser automation for JavaScript-heavy sites
- **Playwright**: Alternative browser automation tool
- **Twisted**: Asynchronous networking library
- **ChromeDriver**: WebDriver for Chrome browser automation

## 🔧 Setup & Installation

### Prerequisites

Before getting started, ensure you have:

- Python 3.7 or higher
- pip package manager
- Chrome browser installed
- ChromeDriver executable in PATH (for Selenium)

### Installation Steps

1. Clone or download the project
2. Navigate to the project directory
3. Install dependencies:
```bash
pip install scrapy selenium scrapy-playwright playwright itemadapter
```

4. Install Playwright browsers:
```bash
playwright install
```

5. Install ChromeDriver (if not already in PATH):
   - Download ChromeDriver from [official site](https://chromedriver.chromium.org/)
   - Add to your system PATH or specify path in settings

6. Verify installation by running:
```bash
scrapy crawl books
```

### Environment Setup

The project includes the following structure:

```
learning/                    # Project root directory
├── scrapy.cfg              # Project configuration
├── learning/               # Main project package
│   ├── __init__.py         # Package initializer
│   ├── items.py            # Data structure definitions
│   ├── middlewares.py      # Request/response processing
│   ├── pipelines.py        # Data processing pipelines
│   ├── settings.py         # Global configurations
│   ├── proxies.json        # Proxy configuration
│   ├── spiders/            # Spider modules
│   └── utils/              # Utility functions
│       └── logger.py       # Dynamic logging module
├── Data/                   # Output directory for scraped data
├── log/                    # Generated log files
└── Websites/               # Static website examples (if any)
```

## ⚙️ Configuration

### settings.py Configuration

The `settings.py` file contains crucial configurations for the scraper:

```python
# Basic settings
BOT_NAME = "learning"
SPIDER_MODULES = ["learning.spiders"]
NEWSPIDER_MODULE = "learning.spiders"
ROBOTSTXT_OBEY = False  # Disables robots.txt compliance (use responsibly)

# Performance settings
CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 16
DOWNLOAD_DELAY = 1  # Delay between requests in seconds

# Browser automation settings
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"
DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

# Selenium configuration
SELENIUM_DRIVER_NAME = 'chrome'
SELENIUM_DRIVER_ARGUMENTS = ['--headless']

# Custom settings
SELENIUM_MAX_REQUESTS = 50  # Restart driver after 50 requests to prevent memory leaks
SELENIUM_PAGE_TIMEOUT = 30  # Page timeout in seconds
PROXY_CONFIG_FILE = 'learning/proxies.json'

# Middleware pipeline
DOWNLOADER_MIDDLEWARES = {
    'learning.middlewares.UserAgentMiddleware': 400,
    'learning.middlewares.SmartProxyMiddleware': 410,
    'learning.middlewares.CookiesMiddleware': 500,
    'learning.middlewares.CaptchaDetectionMiddleware': 520,
    'learning.middlewares.PlaywrightIntegrationMiddleware': 540,
    'learning.middlewares.SeleniumIntegrationMiddleware': 541,
    'learning.middlewares.Retry403Middleware': 550,
}

# Data processing pipelines
ITEM_PIPELINES = {
   'learning.pipelines.LearningPipeline': 300,
   'learning.pipelines.CleanDescriptionPipeline': 310,
   'learning.pipelines.PriceToFloatPipeline': 320,
   'learning.pipelines.AvailabilityPipeline': 330,
   'learning.pipelines.DuplicateItemPipeline': 340,
}
```

### Proxy Configuration

The `proxies.json` file defines proxy pools for different providers:

```json
{
    "brightdata": ["http://user:pass@brightdata.com:8000"],
    "tooltip": ["http://user:pass@tooltip.com:8000"],
    "oxylabs": ["http://user:pass@oxylabs.io:9000"],
    "default": ["http://user:pass@default.com:8000"]
}
```

## 🕷️ Built-in Spiders

### Books Spider (`books.py`)

Located at `learning/spiders/books/books.py`, this spider demonstrates the full capabilities of the framework:

#### Features:
- Crawls all books from the Books to Scrape website
- Follows pagination to scrape multiple pages
- Extracts detailed book information
- Saves data in JSON format

#### Data Extracted:
- Title
- Book URL
- Price
- Image URL
- Description
- UPC code
- Availability count
- Number of reviews

#### Spider Structure:
```python
class BooksSpider(scrapy.Spider):
    name = 'books'

    custom_settings = {
        'FEEDS': {
            '../Data/books/data.json': {
                'format': 'json',
                'overwrite': True
            }
        }
    }

    def start_requests(self):
        # Initiates crawling with the base URL

    def parse(self, response):
        # Extracts links to individual book pages

    def parse_details(self, response):
        # Extracts detailed information from book pages
```

## ⚡ Advanced Features

### 1. Browser Automation with Selenium

- **Shared Driver Instance**: Implements a singleton pattern to reuse a single browser instance across requests
- **Memory Management**: Automatically restarts the browser after a configurable number of requests to prevent memory leaks
- **Thread Safety**: Uses threading locks to handle concurrent requests safely
- **Session Synchronization**: Automatically syncs cookies between Scrapy and Selenium
- **Timeout Handling**: Sets page load timeouts to prevent hanging requests

### 2. Playwright Integration

- **Asynchronous Operations**: Uses Twisted's async reactor for efficient handling
- **Mutual Exclusion**: Prevents conflicts when both Selenium and Playwright are enabled
- **Modern Browser Automation**: Alternative to Selenium with better JavaScript support

### 3. Intelligent Proxy Management

- **Multiple Provider Support**: Works with various proxy providers (Bright Data, Oxylabs, etc.)
- **Automatic Rotation**: Randomly selects proxies from active provider pools
- **Per-Spider Control**: Enable/disable specific providers via spider attributes
- **Configurable**: Centralized proxy configuration in JSON format

### 4. Anti-Detection Mechanisms

- **User Agent Rotation**: Randomly rotates user agents to appear human
- **CAPTCHA Detection**: Identifies and handles CAPTCHA challenges
- **Rate Limiting**: Respects `DOWNLOAD_DELAY` and other limits
- **403/429 Retry Logic**: Automatically retries failed requests

## 🔄 Middleware Modules

### UserAgentMiddleware
Rotates user agents randomly to avoid detection by websites.

### SmartProxyMiddleware
Manages proxy selection and rotation based on spider configuration.

### CookiesMiddleware
Handles cookie synchronization between requests.

### CaptchaDetectionMiddleware
Detects CAPTCHAs and other challenges, with retry mechanisms.

### PlaywrightIntegrationMiddleware
Integrates Playwright with Scrapy for modern browser automation.

### SeleniumIntegrationMiddleware
Implements the advanced browser automation features mentioned above.

### Retry403Middleware
Retries requests that return HTTP 403 or 429 status codes.

## 📊 Data Processing Pipelines

### CleanDescriptionPipeline
Standardizes text formatting by removing newlines, extra spaces, and normalizing content.

### PriceToFloatPipeline
Converts price strings with currency symbols to float values (e.g., "£10.99" → 10.99).

### AvailabilityPipeline
Extracts numerical quantities from availability text (e.g., "In stock (10 available)" → 10).

### DuplicateItemPipeline
Prevents duplicate entries in the same scraping run.

## 💡 How to Use

### Running the Default Spider
```bash
scrapy crawl books
```

### Enabling Browser Automation in Custom Spiders

#### Selenium:
```python
class MySpider(scrapy.Spider):
    name = "my_spider"

    # Enable Selenium automation
    selenium_enable = True

    # Optionally enable a specific proxy provider
    enable_brightdata = True

    def parse(self, response):
        # Response comes from Selenium-rendered page
        # Handle dynamic content here
        pass
```

#### Playwright:
```python
class MySpider(scrapy.Spider):
    name = "my_spider"

    # Enable Playwright automation
    playwright_enable = True

    def start_requests(self):
        yield scrapy.Request(
            "https://example.com",
            meta={"playwright": True},
            callback=self.parse
        )

    def parse(self, response):
        # Handle rendered content
        pass
```

### Using Proxies
To use a specific proxy provider, simply set the corresponding attribute in your spider class:
```python
class MySpider(scrapy.Spider):
    name = "my_spider"
    enable_oxylabs = True  # Enables oxylabs provider from proxies.json
```

### Custom Spiders
Create new spiders by adding files to the `learning/spiders/` directory:

```python
import scrapy
from learning.items import MyItem

class CustomSpider(scrapy.Spider):
    name = 'custom'

    def start_requests(self):
        urls = ['https://example.com']
        for url in urls:
            yield scrapy.Request(url=url, callback=self.parse)

    def parse(self, response):
        item = MyItem()
        # Extract data using XPath or CSS selectors
        item['field'] = response.css('selector::text').get()
        yield item
```

## 📝 Logging System

The project implements a dynamic logging system that:

- Automatically creates spider-specific log directories
- Generates timestamped log files
- Stores logs in `log/<spider_name>/`
- Includes detailed error and warning messages
- Tracks request/response cycles

Log files are created automatically when you run a spider and follow the naming convention: `{timestamp}.log`.

## 🏗️ Project Structure

```
learning/
├── scrapy.cfg                    # Deployment configuration
├── learning/                     # Main package
│   ├── __init__.py               # Package marker
│   ├── items.py                  # Data item definitions
│   ├── middlewares.py            # Request/response processors
│   ├── pipelines.py              # Data processing modules
│   ├── settings.py               # Global settings
│   ├── proxies.json              # Proxy configuration
│   ├── spiders/                  # Spider modules
│   │   ├── __init__.py
│   │   ├── books/
│   │   │   ├── __init__.py
│   │   │   └── books.py          # Books spider implementation
│   │   ├── news/
│   │   └── technology/
│   └── utils/
│       └── logger.py             # Dynamic logging utility
├── Data/                         # Output directory
│   └── books/
│       └── data.json             # Scraped data output
├── log/                          # Log files (auto-generated)
│   └── <spider_name>/
│       └── YYYY-MM-DD_HH-MM-SS.log
└── Websites/                     # Static website examples
```

## 🎯 Best Practices

### Responsible Scraping
- Always check and respect robots.txt files
- Use appropriate delays between requests
- Respect rate limits and terms of service
- Monitor your impact on target websites
- Use proxies to reduce IP-based blocking

### Performance Optimization
- Adjust concurrency settings based on target website capabilities
- Use appropriate delays to avoid overwhelming servers
- Implement proper error handling and retry logic
- Monitor memory usage with browser automation features

### Security Considerations
- Keep proxy credentials secure
- Regularly rotate proxy lists
- Monitor for CAPTCHA challenges
- Use user agent rotation to avoid detection

### Maintenance
- Regularly update dependencies
- Monitor spider performance and error rates
- Update selectors when target websites change
- Clean up old log files periodically

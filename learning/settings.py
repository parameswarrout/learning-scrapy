from learning.utils.logger import configure_dynamic_logging

BOT_NAME = "learning"

SPIDER_MODULES = ["learning.spiders"]
NEWSPIDER_MODULE = "learning.spiders"

PRODUCTION_MODE = False

# Dynamic Log Directory Configuration
LOG_FILE = configure_dynamic_logging()

ROBOTSTXT_OBEY = False
CONCURRENT_REQUESTS = 16
CONCURRENT_REQUESTS_PER_DOMAIN = 16
DOWNLOAD_DELAY = 1

# Reactor Configuration for Playwright
TWISTED_REACTOR = "twisted.internet.asyncioreactor.AsyncioSelectorReactor"

DOWNLOAD_HANDLERS = {
    "http": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
    "https": "scrapy_playwright.handler.ScrapyPlaywrightDownloadHandler",
}

# Selenium Configuration
from shutil import which
SELENIUM_DRIVER_NAME = 'chrome'
SELENIUM_DRIVER_EXECUTABLE_PATH = which('chromedriver')
SELENIUM_DRIVER_ARGUMENTS = ['--headless']  # '--headless' if using chrome instead of firefox
SELENIUM_MAX_REQUESTS = 50  # Restart driver after this many requests to prevent leaks
SELENIUM_PAGE_TIMEOUT = 30  # Seconds to wait for page load before timing out



PROXY_CONFIG_FILE = 'learning/proxies.json'

DOWNLOADER_MIDDLEWARES = {
    'learning.middlewares.UserAgentMiddleware': 400,
    'learning.middlewares.SmartProxyMiddleware': 410,
    'learning.middlewares.CookiesMiddleware': 500,
    'learning.middlewares.CaptchaDetectionMiddleware': 520,
    'learning.middlewares.PlaywrightIntegrationMiddleware': 540,
    'learning.middlewares.SeleniumIntegrationMiddleware': 541,
    'learning.middlewares.Retry403Middleware': 550,
}

ITEM_PIPELINES = {
   'learning.pipelines.LearningPipeline': 300,
   'learning.pipelines.CleanDescriptionPipeline': 310,
   'learning.pipelines.PriceToFloatPipeline': 320,
   'learning.pipelines.AvailabilityPipeline': 330,
   'learning.pipelines.DuplicateItemPipeline': 340,
}


COOKIES_ENABLED = True

FEED_EXPORT_ENCODING = "utf-8"
import random
from scrapy import signals
from scrapy.http import HtmlResponse
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from twisted.internet.threads import deferToThread
import threading
from urllib.parse import urlparse
import json


class UserAgentMiddleware:
    USER_AGENTS = [
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
        "Mozilla/5.0 (X11; Linux x86_64)",
    ]

    def process_request(self, request, spider):
        request.headers['User-Agent'] = random.choice(self.USER_AGENTS)


class SmartProxyMiddleware:
    def __init__(self, proxies):
        self.proxies = proxies

    @classmethod
    def from_crawler(cls, crawler):
        config_path = crawler.settings.get('PROXY_CONFIG_FILE')
        proxies = {}
        try:
            with open(config_path, 'r') as f:
                proxies = json.load(f)
            crawler.engine.logger.info(f"Loaded {len(proxies)} proxy providers from {config_path}")
        except Exception as e:
            crawler.engine.logger.error(f"Failed to load proxy config: {e}")
        
        return cls(proxies=proxies)

    def process_request(self, request, spider):
        # 1. Iterate over all providers in config
        for provider, proxy_list in self.proxies.items():
            # 2. Check if spider has enable_<provider> == True
            #    e.g. enable_brightdata = True
            if getattr(spider, f'enable_{provider}', False):
                if proxy_list:
                    proxy = random.choice(proxy_list)
                    request.meta['proxy'] = proxy
                    spider.logger.debug(f"🌍 Using {provider} proxy: {proxy}")
                    return None # Proxy set, continue
                else:
                    spider.logger.warning(f"⚠️ Provider {provider} enabled but list is empty!")


class CookiesMiddleware:
    def process_request(self, request, spider):
        cookiejar = request.meta.get('cookiejar', 'default')
        spider.logger.info(f"➡️ Request cookiejar: {cookiejar}")

    def process_response(self, request, response, spider):
        cookies = response.headers.getlist('Set-Cookie')
        if cookies:
            spider.logger.info(f"🍪 Cookies received: {cookies}")
        return response


class CaptchaDetectionMiddleware:

    CAPTCHA_KEYWORDS = [
        "captcha",
        "verify you are human",
        "are you human",
        "recaptcha",
        "hcaptcha",
        "cloudflare",
        "challenge-form",
    ]
    MAX_CAPTCHA_RETRY = 2

    def process_response(self, request, response, spider):
        captcha_count = request.meta.get('captcha_retry', 0)
        if captcha_count >= self.MAX_CAPTCHA_RETRY:
            spider.logger.error(
                f"❌ CAPTCHA limit reached: {response.url}"
            )
            return response

        body = response.text.lower()
        for keyword in self.CAPTCHA_KEYWORDS:
            if keyword in body:
                request.meta['captcha_retry'] = captcha_count + 1
                request.meta.pop('proxy', None)
                spider.logger.error(
                    f"🤖 CAPTCHA detected at {response.url}"
                )
                request.meta['captcha_detected'] = True
                return request 

        return response


class PlaywrightIntegrationMiddleware:
    def process_request(self, request, spider):
        # Mutual Exclusion: If Playwright enabled AND Selenium NOT enabled
        if getattr(spider, 'playwright_enable', False) and not getattr(spider, 'selenium_enable', False):
            request.meta['playwright'] = True
            return None


class SeleniumIntegrationMiddleware:
    def __init__(self, driver_name, driver_executable_path, driver_arguments, max_requests, page_timeout):
        self.driver_name = driver_name
        self.driver_executable_path = driver_executable_path
        self.driver_arguments = driver_arguments
        self.max_requests = max_requests
        self.page_timeout = page_timeout
        
        self.driver = None
        self.lock = threading.Lock()
        self.request_count = 0

    @classmethod
    def from_crawler(cls, crawler):
        middleware = cls(
            driver_name=crawler.settings.get('SELENIUM_DRIVER_NAME'),
            driver_executable_path=crawler.settings.get('SELENIUM_DRIVER_EXECUTABLE_PATH'),
            driver_arguments=crawler.settings.get('SELENIUM_DRIVER_ARGUMENTS'),
            max_requests=crawler.settings.getint('SELENIUM_MAX_REQUESTS', 50),
            page_timeout=crawler.settings.getint('SELENIUM_PAGE_TIMEOUT', 30)
        )
        crawler.signals.connect(middleware.spider_opened, signal=signals.spider_opened)
        crawler.signals.connect(middleware.spider_closed, signal=signals.spider_closed)
        return middleware

    def spider_opened(self, spider):
        if getattr(spider, 'selenium_enable', False):
            self._initialize_driver(spider)

    def spider_closed(self, spider):
        self._quit_driver(spider)

    def _initialize_driver(self, spider):
        # Helper to safely init driver
        try:
            options = Options()
            for argument in self.driver_arguments:
                options.add_argument(argument)
            
            service = Service(executable_path=self.driver_executable_path)
            self.driver = webdriver.Chrome(service=service, options=options)
            
            # Set strict timeouts
            self.driver.set_page_load_timeout(self.page_timeout)
            
            self.request_count = 0
            spider.logger.info("🟢 Selenium Driver Initialized")
        except Exception as e:
            spider.logger.error(f"❌ Failed to initialize Selenium driver: {e}")
            self.driver = None

    def _quit_driver(self, spider):
        # Helper to safely quit driver
        if self.driver:
            try:
                self.driver.quit()
            except Exception:
                pass
            self.driver = None
            spider.logger.info("🔴 Selenium Driver Closed")

    def process_request(self, request, spider):
        if request.meta.get('used_selenium'):
            return None

        if not getattr(spider, 'selenium_enable', False):
            return None
        
        if getattr(spider, 'playwright_enable', False):
            return None

        return deferToThread(self._process_shared_driver, request, spider)

    def _process_shared_driver(self, request, spider):
        with self.lock:
            # 1. Check Lifecycle: Needs Restart?
            if self.driver and self.request_count >= self.max_requests:
                spider.logger.info(f"♻️ Max requests ({self.max_requests}) reached. Restarting driver...")
                self._quit_driver(spider)
            
            # 2. Lazy / Recovery Init
            if not self.driver:
                self._initialize_driver(spider)
            
            if not self.driver:
                spider.logger.error("❌ Driver unavailable, skipping Selenium.")
                return None

            try:
                # 3. Clean & Prep
                self.driver.get("about:blank")
                
                if request.cookies:
                    domain = urlparse(request.url).hostname
                    for name, value in request.cookies.items():
                        self.driver.add_cookie({
                            'name': name, 'value': value,
                            'domain': domain, 'path': '/'
                        })

                spider.logger.info(f"🖥️ Selenium Fetching: {request.url}")
                self.driver.get(request.url)
                self.request_count += 1
                
                body = str(self.driver.page_source).encode('utf-8')
                request.meta['used_selenium'] = True
                
                return HtmlResponse(
                    self.driver.current_url,
                    body=body,
                    encoding='utf-8',
                    request=request
                )
            except Exception as e:
                spider.logger.error(f"❌ Selenium Error: {e}")
                # Critical: If we crashed, force restart next time
                self._quit_driver(spider)
                raise e


class Retry403Middleware:
    MAX_RETRY = 3

    def process_response(self, request, response, spider):
        if request.method == "GET" and response.status in [403, 429]:
            retries = request.meta.get('retry_times', 0)
            if retries < self.MAX_RETRY:
                request.meta['retry_times'] = retries + 1
                request.meta.pop('proxy', None)
                spider.logger.warning(
                    f"🔁 Retry {retries + 1} for {request.url} "
                    f"status={response.status}"
                )
                return request
            spider.logger.error(
                f"❌ Gave up after {self.MAX_RETRY} retries: {request.url}"
            )
        return response

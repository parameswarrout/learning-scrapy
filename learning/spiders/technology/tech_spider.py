import scrapy
import os
from learning.items import TechArticleItem

class TechSpider(scrapy.Spider):
    name = "tech_spider"
    
    # Construct the absolute path to the local file
    base_path = os.path.abspath(os.path.join(os.path.dirname(__file__), "../../../Websites/technology.html"))
    start_urls = [f"file:///{base_path}"]

    custom_settings = {
        'FEEDS': {
            '../Data/technology/data.json': {
                'format': 'json',
                'overwrite': True
            }
        }
    }

    def parse(self, response):
        self.logger.info(f"Scraping: {response.url}")
        articles = response.xpath("//div[contains(@class, 'article')]")
        
        for article in articles:
            item = TechArticleItem()
            
            # Extract data using XPath (.// relative to current node)
            item['title'] = article.xpath(".//h2/text()").get()
            item['category'] = article.xpath(".//span[@class='category']/text()").get()
            item['date'] = article.xpath(".//span[@class='date']/text()").get()
            item['description'] = article.xpath(".//p[@class='description']/text()").get()
            item['link'] = article.xpath(".//a/@href").get()
            
            yield item

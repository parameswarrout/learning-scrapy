import scrapy
from learning.items import BooksItem
from urllib.parse import urljoin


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
        url = "https://books.toscrape.com/"
        yield scrapy.Request(
            url=url,
            callback=self.parse
        )

    def parse(self, response):
        links = response.xpath('//article[@class="product_pod"]/div/a/@href').getall()

        for link in links:
            absolute_link = urljoin(response.url, link)
            yield scrapy.Request(url=absolute_link, callback=self.parse_details)

        next_page = response.xpath('//li[@class="next"]/a/@href').get()

        if next_page:
            next_page_url = urljoin(response.url, next_page)
            yield scrapy.Request(url=next_page_url, callback=self.parse)

    def parse_details(self, response):
        item = BooksItem()

        item['title'] = response.xpath('//h1/text()').get()
        item['book_url'] = response.url
        item['price'] = response.xpath('//p[@class="price_color"]/text()').get()
        item['image_url'] = urljoin(
            response.url,
            response.xpath('//img/@src').get()
        )
        item['description'] = response.xpath(
            '//div[@id="product_description"]/following-sibling::p/text()'
        ).get()

        item['upc'] = response.xpath(
            '//tr[th[text()="UPC"]]/td/text()'
        ).get()

        item['availability'] = response.xpath(
            '//tr[th[text()="Availability"]]/td/text()'
        ).get()

        item['number_of_reviews'] = response.xpath(
            '//tr[th[text()="Number of reviews"]]/td/text()'
        ).get()
        print(dict(item))
        yield item

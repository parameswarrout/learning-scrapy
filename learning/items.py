# Define here the models for your scraped items
#
# See documentation in:
# https://docs.scrapy.org/en/latest/topics/items.html

import scrapy


class LearningItem(scrapy.Item):
    # define the fields for your item here like:
    # name = scrapy.Field()
    pass

class TechArticleItem(scrapy.Item):
    title = scrapy.Field()
    category = scrapy.Field()
    date = scrapy.Field()
    description = scrapy.Field()
    link = scrapy.Field()

class BooksItem(scrapy.Item):
    title = scrapy.Field()
    book_url = scrapy.Field()
    price = scrapy.Field()
    image_url = scrapy.Field()
    description = scrapy.Field()
    upc = scrapy.Field()
    availability = scrapy.Field()
    number_of_reviews = scrapy.Field()
    


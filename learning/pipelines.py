from itemadapter import ItemAdapter
import re
from scrapy.exceptions import DropItem

class LearningPipeline:
    def process_item(self, item, spider):
        return item


class CleanDescriptionPipeline:
    def process_item(self, item, spider):
        if item.get('description'):
            desc = item['description'].strip()
            desc = desc.replace('\r', ' ').replace('\n', ' ')
            desc = " ".join(desc.split())
            item['description'] = desc
        return item


class PriceToFloatPipeline:
    def process_item(self, item, spider):
        if item.get('price'):
            price_str = item['price']
            cleaned = re.sub(r'[^\d.]', '', price_str)
            try:
                item['price'] = float(cleaned)
            except ValueError:
                pass
        return item


class AvailabilityPipeline:
    def process_item(self, item, spider):
        if item.get('availability'):
            match = re.search(r'(\d+)', item['availability'])
            if match:
                item['availability'] = int(match.group(1))
            else:
                pass
        return item


class DuplicateItemPipeline:
    def __init__(self):
        self.seen_urls = set()

    def process_item(self, item, spider):
        url = item.get('book_url')
        if url in self.seen_urls:
            raise DropItem(f"Duplicate item found: {url}")
        if url:
            self.seen_urls.add(url)
        return item


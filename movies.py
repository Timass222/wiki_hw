import scrapy
import re
from scrapy.crawler import CrawlerProcess

class MovieSpider(scrapy.Spider):
    name = 'movies'
    start_urls = ['https://ru.wikipedia.org/wiki/Категория:Фильмы_по_алфавиту']

    def clean(self, fragments):
        if not fragments: return ""
        text = " ".join(fragments)
        text = re.sub(r'\[.*?\]', '', text)
        text = text.replace('\xa0', ' ')
        return re.sub(r'\s+', ' ', text).strip().strip(',')

    def parse(self, response):
        links = response.css('#mw-pages .mw-category-group li a::attr(href)').getall()
        for link in links:
            yield response.follow(link, callback=self.parse_movie)

        next_page = response.xpath('//a[contains(text(), "Следующая страница")]/@href').get()
        if next_page:
            yield response.follow(next_page, callback=self.parse)

    def parse_movie(self, response):
        def get_field(label):
            path = f'//tr[th[contains(., "{label}")]]/td//*[not(self::style or self::script)]/text() | //tr[th[contains(., "{label}")]]/td/text()'
            return self.clean(response.xpath(path).getall())

        yield {
            'title': self.clean(response.css('h1#firstHeading *::text').getall()),
            'genre': get_field('Жанр'),
            'director': get_field('Режиссёр'),
            'country': get_field('Стран'),
            'year': get_field('Год') or get_field('выпуска'),
        }

if __name__ == "__main__":
    # Установите желаемый лимит здесь
    LIMIT = 100

    process = CrawlerProcess(settings={
        'USER_AGENT': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'FEEDS': {'films.csv': {'format': 'csv', 'encoding': 'utf8', 'overwrite': True}},
        'LOG_LEVEL': 'INFO',
        'CLOSESPIDER_ITEMCOUNT': LIMIT 
    })

    process.crawl(MovieSpider)
    process.start()

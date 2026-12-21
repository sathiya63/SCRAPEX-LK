import unittest

from bs4 import BeautifulSoup

from scrapex.scraper import parse_book_card, parse_price


class ScraperParsingTests(unittest.TestCase):
    def test_parse_price(self):
        self.assertEqual(parse_price("£51.77"), 51.77)
        self.assertEqual(parse_price("Â£51.77"), 51.77)

    def test_parse_book_card(self):
        html = """
        <article class="product_pod">
          <p class="star-rating Three"></p>
          <h3><a href="catalogue/sample-book_1/index.html" title="Sample Book">Sample</a></h3>
          <div class="product_price">
            <p class="price_color">£12.50</p>
            <p class="instock availability">In stock</p>
          </div>
        </article>
        """
        card = BeautifulSoup(html, "html.parser").select_one("article")
        item = parse_book_card(card, "https://books.toscrape.com/")
        self.assertEqual(item["title"], "Sample Book")
        self.assertEqual(item["price"], 12.50)
        self.assertEqual(item["rating"], "3 stars")
        self.assertEqual(item["stock"], "In stock")
        self.assertTrue(item["url"].startswith("https://books.toscrape.com/"))


if __name__ == "__main__":
    unittest.main()

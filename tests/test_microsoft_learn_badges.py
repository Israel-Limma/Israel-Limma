"""Offline checks for the Microsoft Learn achievement table in the profile."""
import re
import unittest
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlsplit


README = Path(__file__).resolve().parents[1] / "README.md"
START = "<!-- IL-CYBER:START:MICROSOFT-LEARN -->"
END = "<!-- IL-CYBER:END:MICROSOFT-LEARN -->"


class BadgeTable(HTMLParser):
    def __init__(self):
        super().__init__()
        self.cells = []
        self.cell = None

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "td":
            self.cell = {"images": [], "links": [], "text": []}
        elif self.cell is not None:
            if tag == "img":
                self.cell["images"].append(attrs.get("src", ""))
            elif tag == "a":
                self.cell["links"].append(attrs.get("href", ""))

    def handle_data(self, data):
        if self.cell is not None:
            self.cell["text"].append(data.strip())

    def handle_endtag(self, tag):
        if tag == "td" and self.cell is not None:
            self.cells.append(self.cell)
            self.cell = None


class MicrosoftLearnReadmeTests(unittest.TestCase):
    def test_badge_table_has_one_official_icon_per_earned_module(self):
        text = README.read_text(encoding="utf-8")
        self.assertEqual(text.count(START), 1)
        self.assertEqual(text.count(END), 1)
        section = text.split(START, 1)[1].split(END, 1)[0]
        stated_count = re.search(r"(\d+) module badges earned", section)
        self.assertIsNotNone(stated_count)

        table = BadgeTable()
        table.feed(section)
        self.assertEqual(len(table.cells), int(stated_count.group(1)))
        self.assertGreater(len(table.cells), 0)

        titles = set()
        for cell in table.cells:
            label = " ".join(part for part in cell["text"] if part)
            with self.subTest(module=label):
                self.assertTrue(label.endswith("Module assessment passed"))
                title = label.removesuffix("Module assessment passed").strip()
                self.assertTrue(title)
                self.assertNotIn(title, titles)
                titles.add(title)
                self.assertEqual(len(cell["images"]), 1, "Missing or duplicate badge icon")
                url = urlsplit(cell["images"][0])
                self.assertEqual(url.scheme, "https")
                self.assertEqual(url.netloc, "learn.microsoft.com")
                self.assertRegex(url.path, r"^/(?:en-us/)?training/achievements/[^/]+\.svg$")
                self.assertEqual(len(cell["links"]), 1)
                link = urlsplit(cell["links"][0])
                self.assertEqual((link.scheme, link.netloc), ("https", "learn.microsoft.com"))
                self.assertTrue(link.path.endswith("/achievements"))


if __name__ == "__main__":
    unittest.main()

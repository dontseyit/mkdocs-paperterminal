import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from urllib.parse import unquote, urlsplit
from html.parser import HTMLParser

import yaml


ROOT = Path(__file__).parents[1]


class LocalLinks(HTMLParser):
    def __init__(self):
        super().__init__()
        self.urls = []

    def handle_starttag(self, tag, attrs):
        for name, value in attrs:
            if name in {"href", "src"} and value:
                self.urls.append(value)


class ExampleBuildTests(unittest.TestCase):
    def build(self, config, output):
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "mkdocs",
                "build",
                "--strict",
                "-f",
                str(config),
                "-d",
                str(output),
            ],
            cwd=ROOT,
            capture_output=True,
            text=True,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_builds_responsive_site_with_two_audience_paths(self):
        with tempfile.TemporaryDirectory(prefix="paperterminal-site-") as output:
            self.build(ROOT / "example" / "mkdocs.yml", output)
            site = Path(output)
            home = (site / "index.html").read_text()
            self.assertIn("Device users", home)
            self.assertIn("Contributors", home)
            self.assertIn('href="tutorials/first-hour.html"', home)
            self.assertIn('href="how-to/build-and-flash.html"', home)
            self.assertIn("--pt-dark-background: #11191D", home)
            self.assertTrue((site / "assets" / "paperterminal.css").is_file())
            self.assertTrue((site / "assets" / "paperterminal.js").is_file())
            self.assertFalse((site / "css" / "paperterminal.css").exists())
            css = (site / "assets" / "paperterminal.css").read_text()
            self.assertIn("@media (max-width: 67.99rem)", css)
            self.assertIn(":focus-visible", css)
            self.assertIn("prefers-reduced-motion", css)

            index = json.loads((site / "search" / "search_index.json").read_text())
            locations = {doc["location"] for doc in index["docs"]}
            self.assertIn("how-to/build-and-flash.html", locations)

            not_found = (site / "404.html").read_text()
            self.assertIn("This page is not here.", not_found)
            self.assertNotIn("<main id=\"main\"><section class=\"not-found\">", not_found)

            for html_file in site.rglob("*.html"):
                parser = LocalLinks()
                parser.feed(html_file.read_text())
                for url in parser.urls:
                    parts = urlsplit(url)
                    if parts.scheme or parts.netloc:
                        continue
                    relative = unquote(parts.path)
                    target = (site / relative.lstrip("/")) if relative.startswith("/") else (
                        html_file.parent / relative
                    )
                    if relative:
                        self.assertTrue(target.resolve().is_file(), (html_file, url))

    def test_on_this_page_links_the_headings_below_the_title(self):
        with tempfile.TemporaryDirectory(prefix="paperterminal-toc-") as output:
            self.build(ROOT / "example" / "mkdocs.yml", output)
            page = (Path(output) / "how-to" / "build-and-flash.html").read_text()
            toc = page.split('<aside class="page-toc"', 1)[1].split("</aside>", 1)[0]
            self.assertIn('<a href="#build-the-firmware">Build the firmware</a>', toc)
            self.assertIn('<a href="#flash-the-device">Flash the device</a>', toc)
            self.assertNotIn("#build-and-flash", toc)

    def test_page_with_only_a_title_has_no_on_this_page_list(self):
        with tempfile.TemporaryDirectory(prefix="paperterminal-toc-") as output:
            self.build(ROOT / "example" / "mkdocs.yml", output)
            page = (Path(output) / "reference" / "configuration.html").read_text()
            self.assertNotIn('class="page-toc"', page)

    def test_homepage_paths_follow_directory_url_setting(self):
        with tempfile.TemporaryDirectory(prefix="paperterminal-pretty-") as temp:
            temp_path = Path(temp)
            config = yaml.safe_load((ROOT / "example" / "mkdocs.yml").read_text())
            config["docs_dir"] = str(ROOT / "example" / "docs")
            output = temp_path / "site"
            config["site_dir"] = str(output)
            config["use_directory_urls"] = True
            config_file = temp_path / "mkdocs.yml"
            config_file.write_text(yaml.safe_dump(config, sort_keys=False))

            self.build(config_file, output)
            home = (output / "index.html").read_text()
            self.assertIn('href="tutorials/first-hour/"', home)
            self.assertIn('href="how-to/build-and-flash/"', home)
            self.assertTrue((output / "tutorials" / "first-hour" / "index.html").is_file())


if __name__ == "__main__":
    unittest.main()

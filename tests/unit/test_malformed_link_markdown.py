"""A malformed link URL must not replace the whole Markdown with an error message."""

import pytest

from crawl4ai.html2text import safe_urljoin
from crawl4ai.markdown_generation_strategy import DefaultMarkdownGenerator, fast_urljoin

BASE = "https://www.example.edu/history/"
BAD_HREF = "//[www.example.edu/calendar/#/academic](https://www.example.edu/calendar/#/academic)"

PAGE = f"""<html><body>
<h1>Dr. Jane Doe</h1>
<p>Dr. Jane Doe teaches the history of the American South.</p>
<a href="{BAD_HREF}">Academic Calendar</a>
<p>Office hours are on Mondays.</p>
</body></html>"""


def test_malformed_link_keeps_page_content_in_markdown():
    result = DefaultMarkdownGenerator().generate_markdown(PAGE, base_url=BASE)
    assert "Error converting HTML to markdown" not in result.raw_markdown
    assert "Dr. Jane Doe teaches the history" in result.raw_markdown
    assert "Office hours are on Mondays." in result.raw_markdown
    assert "Academic Calendar" in result.raw_markdown


def test_malformed_image_src_keeps_page_content_in_markdown():
    html = '<html><body><p>Before image.</p><img src="//[bad/image.png" alt="pic"><p>After image.</p></body></html>'
    result = DefaultMarkdownGenerator().generate_markdown(html, base_url=BASE)
    assert "Error converting HTML to markdown" not in result.raw_markdown
    assert "Before image." in result.raw_markdown
    assert "After image." in result.raw_markdown


def test_malformed_base_href_keeps_page_content_in_markdown():
    html = '<html><head><base href="//[bad/"></head><body><p>Body text stays.</p><a href="rel.html">Rel</a></body></html>'
    result = DefaultMarkdownGenerator().generate_markdown(html, base_url=BASE)
    assert "Error converting HTML to markdown" not in result.raw_markdown
    assert "Body text stays." in result.raw_markdown


BAD_URLS = [BAD_HREF, "//[bad/x", "ftp://[host/x", "http://[notanip]/", "//ex\u2100ample.com/"]


@pytest.mark.parametrize("bad", BAD_URLS)
def test_safe_urljoin_returns_malformed_url_unchanged(bad):
    assert safe_urljoin(BASE, bad) == bad


def test_safe_urljoin_matches_urljoin_for_valid_urls():
    from urllib.parse import urljoin

    for url in ["/a", "b.html", "../c", "https://x.org/y", "//cdn.example.edu/z.js", "#frag", ""]:
        assert safe_urljoin(BASE, url) == urljoin(BASE, url)


def test_fast_urljoin_keeps_malformed_relative_url():
    # A relative URL that urljoin rejects is returned as written instead of raising.
    assert fast_urljoin("http://[bad/", "x") == "x"


def test_fast_urljoin_unchanged_for_valid_urls():
    assert fast_urljoin(BASE, "page.html").endswith("page.html")
    assert fast_urljoin(BASE, "/root") == "https://www.example.edu/history/root"

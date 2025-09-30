from pm_data_tool.scraping.social import SocialPost, scrape_feed


def test_scrape_feed_basic(monkeypatch):
    html = """
    <html>
        <body>
            <div class="entry">
                <span class="user">alice</span>
                <p class="body">Product launch next week.</p>
                <time>2023-10-01</time>
            </div>
            <div class="entry">
                <span class="user">bob</span>
                <p class="body">Looking for beta testers.</p>
                <time>2023-10-02</time>
            </div>
        </body>
    </html>
    """

    class DummyResponse:
        def __init__(self, text):
            self.text = text

        def read(self):
            return self.text.encode("utf-8")

        @property
        def headers(self):
            class _Headers:
                @staticmethod
                def get_content_charset():
                    return "utf-8"

            return _Headers()

        def __enter__(self):
            return self

        def __exit__(self, exc_type, exc_val, exc_tb):
            return False

    def fake_urlopen(request, timeout):
        target = getattr(request, "full_url", request)
        assert "example.com" in target
        return DummyResponse(html)

    monkeypatch.setattr("pm_data_tool.scraping.social.urlopen", fake_urlopen)

    posts = scrape_feed(
        url="https://example.com/community",
        post_selector=".entry",
        content_selector=".body",
        author_selector=".user",
        timestamp_selector="time",
    )

    assert len(posts) == 2
    assert isinstance(posts[0], SocialPost)
    assert posts[0].metadata["author"] == "alice"
    assert "Product launch" in posts[0].content

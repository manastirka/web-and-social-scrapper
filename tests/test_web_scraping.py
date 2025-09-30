from pm_data_tool.scraping.web import extract_text


def test_extract_text_without_selectors():
    html = """
    <html>
        <head>
            <title>Sample Page</title>
            <meta name="description" content="Example description" />
        </head>
        <body>
            <article>
                <h1>Headline</h1>
                <p>First paragraph.</p>
                <p>Second paragraph.</p>
            </article>
        </body>
    </html>
    """

    data = extract_text(html)
    assert data["title"] == "Sample Page"
    assert data["description"] == "Example description"
    assert "First paragraph." in data["text"]
    assert "Second paragraph." in data["text"]


def test_extract_text_with_selectors():
    html = """
    <html>
        <body>
            <div class="post">Ignore this</div>
            <div class="post target">Important content</div>
        </body>
    </html>
    """

    data = extract_text(html, selectors=[".target"])
    assert data["text"] == "Important content"

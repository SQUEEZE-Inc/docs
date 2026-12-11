"""Check the published version entry points against their local HTML sources."""

from html.parser import HTMLParser
from pathlib import Path


class ApiPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.inside_title = False
        self.titles = []
        self.has_redoc_root = False
        self.has_script = False

    def handle_starttag(self, tag, attrs):
        if tag == "title":
            self.inside_title = True
        if tag == "script":
            self.has_script = True
        if dict(attrs).get("id") == "redoc":
            self.has_redoc_root = True

    def handle_endtag(self, tag):
        if tag == "title":
            self.inside_title = False

    def handle_data(self, data):
        if self.inside_title and data.strip():
            self.titles.append(data.strip())


def main():
    root = Path(__file__).resolve().parents[2]
    readme = (root / "README.md").read_text(encoding="utf-8")
    for version in ("v1", "v2"):
        page_dir = f"suitebook.io/{version}"
        published_url = f"https://squeeze-inc.github.io/docs/{page_dir}/"
        if published_url not in readme:
            raise SystemExit(f"README.md does not link to {published_url}")
        index = root / page_dir / "index.html"
        if not index.is_file():
            raise SystemExit(f"Missing published entry point: {index.relative_to(root)}")
        page = ApiPage()
        source = index.read_text(encoding="utf-8")
        page.feed(source)
        expected_title = f"SQUEEZE suitebook API {version}"
        if expected_title not in page.titles:
            raise SystemExit(f"{page_dir}: missing version-specific title {expected_title!r}")
        if not (page.has_redoc_root and page.has_script and '"openapi":"3.' in source):
            raise SystemExit(f"{page_dir}: missing ReDoc root or embedded OpenAPI data")
        print(f"{page_dir}: README link, version title and embedded OpenAPI page verified")


if __name__ == "__main__":
    main()

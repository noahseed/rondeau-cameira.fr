"""Vérifie le formulaire dans le HTML local, sans envoyer de message."""
from html.parser import HTMLParser
from pathlib import Path
from unittest import TestCase
from urllib.parse import urlsplit


ROOT = Path(__file__).resolve().parents[1]


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.tags = []
        self.html = path.read_text(encoding="utf-8")
        self.feed(self.html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))

    def only(self, tag):
        return [attrs for name, attrs in self.tags if name == tag]


class ContactTest(TestCase):
    def test_native_form_has_labels_and_required_fields(self):
        page = Page(ROOT / "contact/index.html")
        form, = page.only("form")
        endpoint = urlsplit(form["action"])
        self.assertEqual(form["method"].upper(), "POST")
        self.assertEqual((endpoint.scheme, endpoint.netloc), ("https", "formspree.io"))
        self.assertTrue(endpoint.path.startswith("/f/"))
        self.assertEqual(len([b for b in page.only("button") if b.get("type") == "submit"]), 1)

        labels = {attrs.get("for") for attrs in page.only("label")}
        fields = {attrs["name"]: attrs for attrs in page.only("input") + page.only("textarea")}
        self.assertEqual(set(fields), {"name", "email", "message"})
        for name, attrs in fields.items():
            with self.subTest(field=name):
                self.assertIn(attrs["id"], labels)
                self.assertIn("required", attrs)
        self.assertEqual(fields["email"]["type"], "email")
        self.assertEqual(page.only("textarea")[0]["name"], "message")

    def test_form_links_its_visible_guidance(self):
        page = Page(ROOT / "contact/index.html")
        guidance = set(page.only("form")[0]["aria-describedby"].split())
        paragraph_ids = {attrs.get("id") for attrs in page.only("p")}
        self.assertEqual(guidance, {"required-fields", "form-info"})
        self.assertTrue(guidance <= paragraph_ids)

    def test_copyright_works_without_javascript(self):
        for relative in ("index.html", "contact/index.html"):
            with self.subTest(page=relative):
                path = ROOT / relative
                page = Page(path)
                self.assertNotIn("document.write", page.html)
                self.assertIn('<span data-copyright-year>2012</span>', page.html)
                scripts = [attrs for attrs in page.only("script") if "src" in attrs]
                year_script, = [attrs for attrs in scripts if attrs["src"].endswith("copyright.js")]
                self.assertIn("defer", year_script)
                self.assertTrue((path.parent / year_script["src"]).is_file())

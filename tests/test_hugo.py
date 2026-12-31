import json
from html.parser import HTMLParser
from pathlib import Path
import subprocess
import tempfile
import unittest
import xml.etree.ElementTree as ET


THEME = Path(__file__).resolve().parents[1]


class Scripts(HTMLParser):
    def __init__(self, html):
        super().__init__()
        self.scripts = []
        self.current = None
        self.feed(html)

    def handle_starttag(self, tag, attrs):
        if tag == "script":
            self.current = {"attrs": dict(attrs), "code": ""}
            self.scripts.append(self.current)

    def handle_endtag(self, tag):
        if tag == "script":
            self.current = None

    def handle_data(self, data):
        if self.current is not None:
            self.current["code"] += data


class HugoIntegrationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory(prefix=".hugo-test-", dir=THEME)
        cls.addClassCleanup(cls.temp.cleanup)
        cls.project = Path(cls.temp.name)
        config = f'''baseURL = "https://example.org/"
locale = "en-us"
title = "Theme test"
theme = {json.dumps(THEME.name)}
[pagination]
pagerSize = 1
[taxonomies]
tag = "tags"
topic = "topics"
[markup.goldmark.renderer]
unsafe = true
[params]
description = "Site description"
disable_mathjax = true
highlightjs = "androidstudio"
highlightjs_extra_languages = ["yaml"]
goatcounterAnalytics = "example"
googleAnalytics = "G-EXAMPLE"
disqus = "example"
commento = true
custom_css = ["css/local.css", "https://example.org/remote.css", {{url = "css/map.css", integrity = "sha256-test", crossorigin = "anonymous"}}]
custom_js = ["js/local.js", "https://example.org/remote.js", {{url = "https://example.org/map.js", integrity = "sha256-test", crossorigin = "anonymous"}}]
[params.social]
github = "example"
[params.piwikAnalytics]
siteid = 1
piwikroot = "https://analytics.example.org/"
[params.telegram]
siteID = "example"
limit = 5
'''
        (cls.project / "hugo.toml").write_text(config)
        files = {
            "content/about.md": '---\ntitle: About\ndescription: Page description\n---\nAbout content',
            "content/posts/_index.md": '---\ntitle: Archive\n---\nArchive introduction',
            "content/docs/_index.md": '---\ntitle: Documentation\n---\nDocumentation introduction',
            "content/docs/guide.md": '---\ntitle: Guide\n---\nGuide content',
            "content/legacy/_index.md": '---\ntitle: Legacy archive\ntype: posts\nlayout: post\n---\n',
            "content/legacy/old.md": '---\ntitle: Old post\ntype: archived\ndate: 2023-01-01\n---\nOld content',
        }
        shortcodes = '''
{{< fluid_img "one.png" >}}
{{< fluid_img src="two.png" alt="Named image" >}}
{{< fluid_img src="three.png" caption="Caption fallback" >}}
{{< fluid_imgs "pure-u-1|four.png|Gallery image" >}}
{{< pure_table "Name|Value" "Item|Result" >}}
{{< note >}}**Note content**{{< /note >}}
'''
        for number in range(1, 4):
            files[f"content/posts/post-{number}.md"] = (
                f'---\ntitle: Post {number}\ndate: 2024-01-0{number}T12:00:00Z\n'
                'tags: [Example]\ntopics: [Testing]\n---\n'
                f'Post {number} content\n\n{shortcodes}'
            )
        for filename, content in files.items():
            path = cls.project / filename
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(content)
        for environment in ["production", "development"]:
            result = subprocess.run(
                ["hugo", "--source", str(cls.project), "--themesDir", str(THEME.parent),
                 "--destination", str(cls.project / environment), "--environment", environment,
                 "--noBuildLock", "--logLevel", "info", "--printPathWarnings", "--panicOnWarning"],
                capture_output=True, text=True,
            )
            output = result.stdout + result.stderr
            if result.returncode or "deprecated" in output or "WARN" in output:
                raise AssertionError(output)

    def page(self, path, environment="production"):
        return (self.project / environment / path).read_text()

    def test_home_pagination_and_archive(self):
        self.assertIn("Post 3 content", self.page("index.html"))
        self.assertNotIn("Post 2 content", self.page("index.html"))
        self.assertIn("Post 2 content", self.page("page/2/index.html"))
        archive = self.page("posts/index.html")
        self.assertIn("Archive introduction", archive)
        self.assertIn("<h2>2024</h2>", archive)
        for number in range(1, 4):
            self.assertIn(f">Post {number}</a>", archive)
        self.assertIn(">Old post</a>", self.page("legacy/index.html"))

    def test_generic_section_and_404(self):
        section = self.page("docs/index.html")
        self.assertIn("<h1>Documentation</h1>", section)
        self.assertIn("Documentation introduction", section)
        self.assertIn("Guide content", section)
        not_found = self.page("404.html")
        self.assertIn("404 — Page not found", not_found)
        self.assertIn('href="https://example.org/">Return to home page</a>', not_found)
        for page in [section, not_found]:
            self.assertIn('<div id="menu">', page)
            self.assertIn("</body>", page)

    def test_retired_share_button_is_removed(self):
        page = self.page("posts/post-3/index.html")
        self.assertNotIn("plus.google.com", page)
        self.assertNotIn("Share on Google+", page)
        self.assertIn("Share on Facebook", page)
        self.assertIn('title="Tweet"', page)

    def test_highlighting_waits_for_deferred_scripts(self):
        scripts = Scripts(self.page("posts/post-3/index.html")).scripts
        highlight = [s for s in scripts if "highlight.js/" in s["attrs"].get("src", "")]
        self.assertEqual(len(highlight), 2)
        self.assertTrue(highlight[0]["attrs"]["src"].endswith("/highlight.min.js"))
        self.assertTrue(highlight[1]["attrs"]["src"].endswith("/languages/yaml.min.js"))
        for script in highlight:
            self.assertIn("defer", script["attrs"])
            self.assertNotIn("async", script["attrs"])
        initializer, = [s["code"] for s in scripts if "hljs.highlightAll" in s["code"]]
        check = '''
const assert = require('node:assert/strict');
const vm = require('node:vm');
let ready;
let calls = 0;
const globals = {document: {addEventListener(event, callback) {
  assert.equal(event, 'DOMContentLoaded');
  ready = callback;
}}};
vm.runInNewContext(process.argv[1], globals);
assert.equal(calls, 0);
globals.hljs = {highlightAll() { calls++; }};
assert.equal(typeof ready, 'function');
ready();
assert.equal(calls, 1);
'''
        result = subprocess.run(["node", "-e", check, initializer], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_pages_taxonomies_and_feed(self):
        self.assertIn('content="Page description"', self.page("about/index.html"))
        for taxonomy, term in [("tags", "example"), ("topics", "testing")]:
            self.assertIn(f'href="{term}"', self.page(f"{taxonomy}/index.html"))
            page = self.page(f"{taxonomy}/{term}/index.html")
            self.assertIn('content="Site description"', page)
            for number in range(1, 4):
                self.assertIn(f"Post {number} content", page)
            feed = ET.fromstring(self.page(f"{taxonomy}/{term}/index.xml"))
            self.assertEqual(len(feed.findall("./channel/item")), 3)

    def test_shortcodes_and_optional_integrations(self):
        page = self.page("posts/post-3/index.html")
        for fragment in [
            'src="one.png"', 'alt="Named image"', 'alt="Caption fallback"',
            'alt="Gallery image"', '<td>Result</td>', '<strong>Note content</strong>',
            'hljs.highlightAll();', 'languages/yaml.min.js', 'https://github.com/example',
            'https://example.goatcounter.com/count', 'G-EXAMPLE', 'disqus_thread',
            'commento_thread', 'telegram_thread', 'analytics.example.org',
        ]:
            self.assertIn(fragment, page)

    def test_custom_asset_integrity_depends_on_environment(self):
        production = self.page("index.html")
        development = self.page("index.html", "development")
        for fragment in ['css/local.css', 'remote.css', 'css/map.css', 'js/local.js', 'remote.js', 'map.js']:
            self.assertIn(fragment, production)
            self.assertIn(fragment, development)
        self.assertEqual(production.count('integrity="sha256-test"'), 2)
        self.assertNotIn('integrity="sha256-test"', development)


if __name__ == "__main__":
    unittest.main()

"""Tests for the render builds and the import command (carve.py, outside Sublime).

The integration cases run a real Carve 0.2 CLI when CARVE_LINT_NEW names it.
"""

import json
import os
import re
import shlex
import subprocess
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from test_lint_include_root import ROOT, carve

CLI = os.environ.get("CARVE_LINT_NEW")


def read_json(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as handle:
        return json.loads(re.sub(r"^\s*//.*$", "", handle.read(), flags=re.M))


def build_variants():
    return {v["name"]: v.get("shell_cmd") for v in read_json("Carve.sublime-build")["variants"]}


class FakeView:
    """A view whose heading markers stand at the (row, column) pairs given."""

    def __init__(self, text, headings):
        self.text = text
        self.headings = headings

    def text_point(self, row, col):
        return (row, col)

    def match_selector(self, point, selector):
        assert selector == "punctuation.definition.heading.carve"
        return point in self.headings

    def size(self):
        return len(self.text)

    def substr(self, region):
        return self.text


class Commands(unittest.TestCase):
    def test_the_render_builds_use_the_0_2_commands(self):
        variants = build_variants()
        self.assertEqual(variants["Render HTML to stdout"], 'carve render "$file"')
        self.assertEqual(
            variants["Render HTML to file"], 'carve render "$file" > "${file_base_name}.html"'
        )
        self.assertEqual(variants["Render ANSI preview"], 'carve render --to ansi "$file"')

    def test_import_formats(self):
        for path, fmt in (("a.md", "gfm"), ("a.markdown", "gfm"), ("a.html", "html"),
                          ("a.HTM", "html"), ("a.crv", None), (None, None)):
            self.assertEqual(carve.import_format(path), fmt)

    def test_the_palette_names_carve_import(self):
        captions = {c["command"]: c["caption"] for c in read_json("Default.sublime-commands")}
        self.assertIn("(carve import)", captions["carve_import"])

    def test_crossrefs_reach_both_heading_spellings(self):
        text = "= First one\n\n{#own}\n== Second\n\n # Third\n\ntext\n= no\n"
        view = FakeView(text, {(0, 0), (3, 0), (5, 1)})
        with mock.patch.object(carve.sublime, "Region", lambda a, b: (a, b), create=True):
            ids = carve.heading_ids(view)
        self.assertEqual(ids, {"First-one": 0, "own": 3, "Second": 3, "Third": 5})


@unittest.skipUnless(CLI, "CARVE_LINT_NEW not set")
class WithCli(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.tmp = tmp.name

    def write(self, name, text):
        path = os.path.join(self.tmp, name)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        return path

    def build(self, name):
        path = self.write("doc.crv", "= Hi\n")
        cmd = build_variants()[name].replace("${file_base_name}", "doc").replace("$file", path)
        cmd = re.sub(r"^carve\b", lambda _: CLI, cmd)
        return subprocess.run(cmd, shell=True, cwd=self.tmp, stdout=subprocess.PIPE, check=True).stdout.decode("utf-8")

    def test_render_builds(self):
        self.assertIn("<h1>Hi</h1>", self.build("Render HTML to stdout"))
        self.assertIn("\x1b[", self.build("Render ANSI preview"))
        self.build("Render HTML to file")
        with open(os.path.join(self.tmp, "doc.html"), encoding="utf-8") as handle:
            self.assertIn("<h1>Hi</h1>", handle.read())

    def test_import_writes_the_converted_file(self):
        sublime = mock.Mock()
        with mock.patch.object(carve, "sublime", sublime):
            for name, text in (("a.md", "# Hi\n\n**b**\n"), ("b.html", "<h1>Hi</h1><p><b>b</b></p>")):
                source = self.write(name, text)
                target = os.path.splitext(source)[0] + ".crv"
                command = carve.CarveImportCommand()
                command.convert(shlex.split(CLI), carve.import_format(source), source, target)
                sublime.error_message.assert_not_called()
                with open(target, encoding="utf-8") as handle:
                    self.assertEqual(handle.read(), "= Hi\n\n*b*\n")


if __name__ == "__main__":
    unittest.main()

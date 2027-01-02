"""Tests for tools/build_catalog.py: README badge step and the schematic SVG check. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import importlib.util
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "tools" / "build_catalog.py"


def load_builder():
    spec = importlib.util.spec_from_file_location("build_catalog", SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class RewriteBadgeTest(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = load_builder()
        self.tmp = tempfile.TemporaryDirectory()
        self.readme = Path(self.tmp.name) / "README.md"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_badge_present_is_replaced(self) -> None:
        self.readme.write_text(
            "# x\n![figures](https://img.shields.io/badge/figures-12-blue)\n", encoding="utf-8")
        self.assertTrue(self.mod.rewrite_badge(115, self.readme))
        self.assertIn("badge/figures-115-blue", self.readme.read_text(encoding="utf-8"))

    def test_no_badge_is_skipped(self) -> None:
        text = "# x\nNo badge here.\n"
        self.readme.write_text(text, encoding="utf-8")
        self.assertFalse(self.mod.rewrite_badge(115, self.readme))
        self.assertEqual(self.readme.read_text(encoding="utf-8"), text)


class VectorSvgTest(unittest.TestCase):
    def setUp(self) -> None:
        self.mod = load_builder()
        self.tmp = tempfile.TemporaryDirectory()
        self.svg = Path(self.tmp.name) / "figure.svg"

    def tearDown(self) -> None:
        self.tmp.cleanup()

    def test_native_text_passes(self) -> None:
        self.svg.write_text('<svg xmlns="http://www.w3.org/2000/svg"><rect/><text>QC</text></svg>', encoding="utf-8")
        self.mod.check_vector_svg(self.svg)

    def test_embedded_bitmap_fails(self) -> None:
        for body in (
            '<image href="data:image/png;base64,AAAA"/>',
            '<switch><foreignObject><div>QC</div></foreignObject></switch>',
        ):
            self.svg.write_text(f'<svg xmlns="http://www.w3.org/2000/svg">{body}</svg>', encoding="utf-8")
            with self.assertRaises(SystemExit):
                self.mod.check_vector_svg(self.svg)

    def test_fallback_parser_reads_flow_lists(self) -> None:
        text = (
            "tags: [calibration, 'reliability-diagram']\n"
            "packages: [matplotlib, numpy]\n"
            "cells: [2, 1]\n"
        )
        data = self.mod._parse_fallback(text)
        self.assertEqual(data["tags"], ["calibration", "reliability-diagram"])
        self.assertEqual(data["packages"], ["matplotlib", "numpy"])
        self.assertEqual(data["cells"], ["2", "1"])
        parsed = self.mod._parse_fallback(
            (ROOT / "figures/comparison/calibration-before-after/meta.yaml").read_text(encoding="utf-8")
        )
        self.assertIsInstance(parsed["tags"], list)
        self.assertIsInstance(parsed["packages"], list)
        self.assertIn("scipy", parsed["packages"])

    def test_fallback_parser_reads_quoted_column_names(self) -> None:
        parsed = self.mod._parse_fallback(
            (ROOT / "figures/heatmap/confusion-matrix/meta.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(list(parsed["data_columns"]), ["true", "predicted", "count"])
        parsed = self.mod._parse_fallback(
            (ROOT / "figures/comparison/caterpillar-re/meta.yaml").read_text(encoding="utf-8")
        )
        self.assertEqual(list(parsed["data_columns"]), ["group", "y"])

    def test_committed_schematics_are_vector(self) -> None:
        svgs = sorted((ROOT / "figures" / "schematic").glob("*/figure.svg"))
        self.assertEqual(len(svgs), 63)
        for svg in svgs:
            self.mod.check_vector_svg(svg)


if __name__ == "__main__":
    unittest.main()

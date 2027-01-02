"""Taxonomy merge, alias search, and facet filters. Run: python3 -m unittest discover tests"""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog.json"
TAXONOMY = ROOT / "catalog" / "taxonomy.yaml"
BUILDER = ROOT / "tools" / "build_catalog.py"
FINDER = ROOT / "tools" / "find_figure.py"

INDEXED_DATA = {
    "forest-with-table",
    "km-risk-table",
    "raincloud-paired",
    "spatial-spot-map",
    "ld-triangle",
    "gwas-regional",
    "enrichment-network",
    "joint-sfs",
}
SKIPPED_SCHEMATICS = {
    "active-learning-discovery",
    "tree-of-thoughts",
    "ai-scientist-loop",
}


def load_module(name: str, path: Path):
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


def run_find(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        [sys.executable, str(FINDER), *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        encoding="utf-8",
    )


class TaxonomyCatalogTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        cls.figures = cls.catalog["figures"]
        cls.by_slug = {row["slug"]: row for row in cls.figures}
        cls.builder = load_module("build_catalog", BUILDER)

    def test_taxonomy_file_and_vocab(self) -> None:
        self.assertTrue(TAXONOMY.exists())
        loaded = self.builder.load_taxonomy()
        fallback = self.builder.parse_indented_yaml(TAXONOMY.read_text(encoding="utf-8"))
        self.assertEqual(set(loaded["figures"]), set(fallback["figures"]))
        self.assertIn("domains", self.catalog["taxonomy"])
        self.assertIn("data_shapes", self.catalog["taxonomy"])
        self.assertGreaterEqual(len(self.catalog["taxonomy"]["domains"]), 10)

    def test_indexed_python_plots_and_skipped_schematics(self) -> None:
        for slug in INDEXED_DATA:
            self.assertIn(slug, self.by_slug)
            self.assertEqual(self.by_slug[slug]["lang"], "Python")
        for slug in SKIPPED_SCHEMATICS:
            self.assertNotIn(slug, self.by_slug)
        data_dirs = []
        for meta in (ROOT / "figures").glob("*/*/meta.yaml"):
            text = meta.read_text(encoding="utf-8")
            if "category: schematic" in text or "category: 'schematic'" in text:
                continue
            data_dirs.append(meta.parent.name)
        missing = [slug for slug in data_dirs if slug not in self.by_slug]
        self.assertEqual(missing, [])

    def test_every_catalog_figure_has_taxonomy_fields(self) -> None:
        for row in self.figures:
            self.assertTrue(row.get("domains"), row["slug"])
            self.assertTrue(row.get("data_shapes"), row["slug"])
            self.assertTrue(row.get("chart_family"), row["slug"])
            self.assertTrue(row.get("question"), row["slug"])
            self.assertIsInstance(row.get("aliases"), list)
            self.assertIsInstance(row.get("alternatives"), list)
            self.assertTrue(row.get("indexed"))

    def test_alias_search_text(self) -> None:
        self.assertIn("山峦图", self.by_slug["ridgeline"]["search_text"])
        self.assertIn("雨云图", self.by_slug["raincloud"]["search_text"])
        self.assertIn("曼特尔检验", self.by_slug["mantel-plot"]["search_text"])
        self.assertIn("桑基图", self.by_slug["alluvial"]["search_text"])

    def test_omit_check_fails_for_missing_data_plot(self) -> None:
        figures = [row for row in self.figures if row["slug"] != "volcano"]
        with self.assertRaises(SystemExit) as caught:
            self.builder.check_index_coverage(figures)
        self.assertIn("volcano", str(caught.exception))


class FindFigureFacetTest(unittest.TestCase):
    def test_alias_query_finds_ridgeline(self) -> None:
        proc = run_find("山峦图", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = json.loads(proc.stdout)
        self.assertEqual(rows[0]["slug"], "ridgeline")
        self.assertIn("山峦图", rows[0]["aliases"])

    def test_alias_query_finds_raincloud_mantel_sankey(self) -> None:
        for query, slug in (("雨云图", "raincloud"), ("曼特尔检验", "mantel-plot"), ("桑基图", "alluvial")):
            proc = run_find(query, "--json", "--limit", "10")
            self.assertEqual(proc.returncode, 0, proc.stderr)
            slugs = [row["slug"] for row in json.loads(proc.stdout)]
            self.assertIn(slug, slugs, query)

    def test_domain_and_shape_filters(self) -> None:
        proc = run_find("--domain", "single-cell", "--data-shape", "embedding", "--limit", "50", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = json.loads(proc.stdout)
        self.assertTrue(rows)
        for row in rows:
            self.assertIn("single-cell", row["domains"])
            self.assertIn("embedding", row["data_shapes"])

    def test_family_lang_cells_filters(self) -> None:
        proc = run_find("--family", "clinical-stats", "--lang", "Python", "--cells", "2x2", "--limit", "50", "--json")
        self.assertEqual(proc.returncode, 0, proc.stderr)
        rows = json.loads(proc.stdout)
        self.assertTrue(rows)
        for row in rows:
            self.assertEqual(row["chart_family"], "clinical-stats")
            self.assertEqual(row["lang"], "Python")
            self.assertEqual(row["cells"], "2x2")

    def test_list_facets_and_alternatives(self) -> None:
        facets = run_find("--list-facets", "--json")
        self.assertEqual(facets.returncode, 0, facets.stderr)
        payload = json.loads(facets.stdout)
        self.assertIn("domain", payload)
        self.assertIn("single-cell", payload["domain"])
        alts = run_find("--alternatives", "ridgeline", "--json")
        self.assertEqual(alts.returncode, 0, alts.stderr)
        rows = json.loads(alts.stdout)
        self.assertEqual(rows[0]["slug"], "ridgeline")
        self.assertGreaterEqual(len(rows), 2)

    def test_json_includes_taxonomy_fields(self) -> None:
        row = json.loads(run_find("--slug", "volcano", "--json").stdout)[0]
        self.assertIn("bulk-transcriptomics", row["domains"])
        self.assertTrue(row["question"])
        self.assertTrue(row["aliases"])


if __name__ == "__main__":
    unittest.main()

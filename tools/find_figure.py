#!/usr/bin/env python3
"""Find a paper-viz figure in catalog.json.

Usage:
  python3 tools/find_figure.py volcano
  python3 tools/find_figure.py 差异基因
  python3 tools/find_figure.py 山峦图
  python3 tools/find_figure.py --category population-genetics
  python3 tools/find_figure.py --domain single-cell
  python3 tools/find_figure.py --data-shape embedding
  python3 tools/find_figure.py --family matrix-heatmap
  python3 tools/find_figure.py --lang Python --cells 2x2
  python3 tools/find_figure.py --column pvalue
  python3 tools/find_figure.py --slug volcano --json
  python3 tools/find_figure.py --list-facets
  python3 tools/find_figure.py --alternatives ridgeline

Reads catalog.json at the repository root (stdlib only). Rank: exact slug,
title or alias, then title / tags / slug / aliases, then when_to_use /
customize / question / data_columns. Prints the top matches (default 5).
Exit code 1 when nothing matches.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CATALOG = ROOT / "catalog.json"
GALLERY = "https://xuzhen-li.github.io/paper-viz"
RAW = "https://raw.githubusercontent.com/Xuzhen-Li/paper-viz/main"

DOWNLOADS = {
    "R": ("plot.R", "data.csv", "make_data.R"),
    "Python": ("plot.py", "data.csv", "make_data.py"),
    "drawio": ("template.drawio", "figure.svg"),
}
RUN = {
    "R": "Rscript plot.R",
    "Python": "python3 plot.py",
    "drawio": "open template.drawio",
}
FACET_FIELDS = (
    ("domain", "domains"),
    ("data_shape", "data_shapes"),
    ("family", "chart_family"),
    ("visual_style", "visual_style"),
    ("lang", "lang"),
    ("cells", "cells"),
    ("category", "category"),
)


def load_catalog(path: Path = CATALOG) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise SystemExit(f"missing {path.name}") from None
    except json.JSONDecodeError as exc:
        raise SystemExit(f"{path.name}: {exc}") from None
    if not isinstance(data, dict) or not isinstance(data.get("figures"), list):
        raise SystemExit(f"{path.name}: expected an object with a figures list")
    return data


def load_figures(path: Path = CATALOG) -> list[dict]:
    return load_catalog(path)["figures"]


def _fold(value: object) -> str:
    return str(value or "").casefold()


def _aliases(fig: dict) -> list[str]:
    return [_fold(alias) for alias in fig.get("aliases") or [] if str(alias).strip()]


def figure_cells(fig: dict) -> str:
    canvas = fig.get("canvas") or {}
    cells = canvas.get("cells") if isinstance(canvas, dict) else None
    return str(cells or "").strip().lower().replace("×", "x")


def _alias_hit(query: str, alias: str) -> bool:
    if not alias:
        return False
    if query in alias:
        return True
    if alias in query:
        if any("\u4e00" <= ch <= "\u9fff" for ch in alias):
            return True
        return len(alias) >= 4
    return False


def match_rank(fig: dict, query: str) -> int | None:
    """0 exact slug/title/alias, 1 title/tags/slug/alias, 2 prose or columns. None if no hit.

    An empty query is not a match. Callers that filter without a keyword skip this.
    """
    q = query.casefold().strip()
    if not q:
        return None
    slug = _fold(fig.get("slug"))
    title = _fold(fig.get("title"))
    title_zh = _fold(fig.get("title_zh"))
    aliases = _aliases(fig)
    if q in {slug, title, title_zh} or q in aliases:
        return 0
    tags = [_fold(tag) for tag in fig.get("tags") or []]
    if (
        q in title
        or q in title_zh
        or q in slug
        or any(q in tag for tag in tags)
        or any(_alias_hit(q, alias) for alias in aliases)
    ):
        return 1
    columns = fig.get("data_columns") or {}
    blob = "\n".join(
        [
            _fold(fig.get("when_to_use")),
            _fold(fig.get("customize")),
            _fold(fig.get("question")),
            " ".join(_fold(item) for item in fig.get("domains") or []),
            " ".join(_fold(item) for item in fig.get("data_shapes") or []),
            _fold(fig.get("chart_family")),
            " ".join(_fold(key) for key in columns),
            " ".join(_fold(value) for value in columns.values()),
        ]
    )
    if q in blob:
        return 2
    return None


def _has_facet(fig: dict, field: str, wanted: str) -> bool:
    if not wanted:
        return True
    needle = wanted.casefold()
    if field == "chart_family":
        return _fold(fig.get("chart_family")) == needle
    if field == "lang":
        return _fold(fig.get("lang")) == needle
    if field == "cells":
        return figure_cells(fig) == needle.replace("×", "x")
    if field == "category":
        return _fold(fig.get("category")) == needle
    values = fig.get(field) or []
    if isinstance(values, str):
        values = [values]
    return any(_fold(item) == needle for item in values)


def passes_filters(
    fig: dict,
    *,
    category: str,
    column: str,
    slug: str,
    domain: str = "",
    data_shape: str = "",
    family: str = "",
    lang: str = "",
    cells: str = "",
) -> bool:
    if slug and _fold(fig.get("slug")) != slug.casefold():
        return False
    if category and _fold(fig.get("category")) != category.casefold():
        return False
    if column:
        keys = {_fold(key) for key in (fig.get("data_columns") or {})}
        if column.casefold() not in keys:
            return False
    if not _has_facet(fig, "domains", domain):
        return False
    if not _has_facet(fig, "data_shapes", data_shape):
        return False
    if not _has_facet(fig, "chart_family", family):
        return False
    if not _has_facet(fig, "lang", lang):
        return False
    if not _has_facet(fig, "cells", cells):
        return False
    return True


def search(
    figures: list[dict],
    query: str = "",
    *,
    category: str = "",
    column: str = "",
    slug: str = "",
    domain: str = "",
    data_shape: str = "",
    family: str = "",
    lang: str = "",
    cells: str = "",
    limit: int = 5,
) -> list[dict]:
    query = query.strip()
    filtered = bool(category or column or slug or domain or data_shape or family or lang or cells)
    if not query and not filtered:
        return []
    hits: list[tuple[int, str, dict]] = []
    for fig in figures:
        if not passes_filters(
            fig,
            category=category,
            column=column,
            slug=slug,
            domain=domain,
            data_shape=data_shape,
            family=family,
            lang=lang,
            cells=cells,
        ):
            continue
        rank = 0 if not query else match_rank(fig, query)
        if rank is None:
            continue
        hits.append((rank, str(fig.get("slug") or ""), fig))
    hits.sort(key=lambda item: (0 if query and item[1].casefold() == query.casefold() else 1, item[0], item[1]))
    if limit < 0:
        limit = 0
    return [fig for _rank, _slug, fig in hits[:limit]]


def suggest_aliases(figures: list[dict], query: str, limit: int = 5) -> list[str]:
    q = query.casefold().strip()
    if not q:
        return []
    scored: list[tuple[int, str]] = []
    seen = set()
    for fig in figures:
        for alias in fig.get("aliases") or []:
            text = str(alias).strip()
            folded = text.casefold()
            if not folded or folded in seen:
                continue
            if _alias_hit(q, folded):
                seen.add(folded)
                scored.append((0 if folded.startswith(q) or q.startswith(folded) else 1, text))
    scored.sort(key=lambda item: (item[0], item[1].casefold()))
    return [text for _score, text in scored[:limit]]


def list_facets(figures: list[dict]) -> dict[str, dict[str, int]]:
    counts: dict[str, dict[str, int]] = {name: {} for name, _field in FACET_FIELDS}
    for fig in figures:
        counts["family"][str(fig.get("chart_family") or "")] = counts["family"].get(str(fig.get("chart_family") or ""), 0) + 1
        counts["lang"][str(fig.get("lang") or "")] = counts["lang"].get(str(fig.get("lang") or ""), 0) + 1
        counts["category"][str(fig.get("category") or "")] = counts["category"].get(str(fig.get("category") or ""), 0) + 1
        cells = figure_cells(fig) or "unknown"
        counts["cells"][cells] = counts["cells"].get(cells, 0) + 1
        for domain in fig.get("domains") or []:
            counts["domain"][str(domain)] = counts["domain"].get(str(domain), 0) + 1
        for shape in fig.get("data_shapes") or []:
            counts["data_shape"][str(shape)] = counts["data_shape"].get(str(shape), 0) + 1
        for style in fig.get("visual_style") or []:
            counts["visual_style"][str(style)] = counts["visual_style"].get(str(style), 0) + 1
    for name in counts:
        counts[name] = {key: counts[name][key] for key in sorted(counts[name]) if key}
    return counts


def format_facets(counts: dict[str, dict[str, int]]) -> str:
    blocks = []
    for name, _field in FACET_FIELDS:
        lines = [f"{name}:"]
        for key, n in counts.get(name, {}).items():
            lines.append(f"  {key}: {n}")
        blocks.append("\n".join(lines))
    return "\n\n".join(blocks) + "\n"


def _downloads(fig: dict) -> list[dict]:
    names = DOWNLOADS.get(str(fig.get("lang")), DOWNLOADS["R"])
    by_name = {item.get("name"): item for item in fig.get("downloads") or []}
    found = []
    directory = str(fig.get("dir") or "").strip("/")
    for name in names:
        item = by_name.get(name) or {}
        raw = item.get("raw")
        if not raw and directory:
            raw = f"{RAW}/{directory}/{name}"
            if not item:
                continue
        if raw:
            found.append({"name": name, "raw": raw})
    return found


def _variants(fig: dict) -> list[dict]:
    rows = []
    for item in fig.get("variants") or []:
        rows.append(
            {
                "slug": item.get("slug"),
                "variant_label": item.get("variant_label"),
                "title": item.get("title"),
                "title_zh": item.get("title_zh"),
            }
        )
    return rows


def project(fig: dict) -> dict:
    lang = str(fig.get("lang") or "R")
    directory = str(fig.get("dir") or "")
    command = RUN.get(lang, RUN["R"])
    variant_of = fig.get("variant_of") or None
    canvas = fig.get("canvas") if isinstance(fig.get("canvas"), dict) else {}
    return {
        "slug": fig.get("slug"),
        "title": fig.get("title"),
        "title_zh": fig.get("title_zh"),
        "path": directory,
        "category": fig.get("category"),
        "lang": lang,
        "variants": _variants(fig),
        "variant_of": variant_of,
        "data_columns": {str(k): str(v) for k, v in dict(fig.get("data_columns") or {}).items()},
        "domains": list(fig.get("domains") or []),
        "data_shapes": list(fig.get("data_shapes") or []),
        "chart_family": fig.get("chart_family"),
        "visual_style": list(fig.get("visual_style") or []),
        "aliases": list(fig.get("aliases") or []),
        "question": fig.get("question"),
        "alternatives": list(fig.get("alternatives") or []),
        "panels": fig.get("panels"),
        "cells": figure_cells(fig) or None,
        "canvas": canvas or None,
        "run": f"cd {directory} && {command}",
        "downloads": _downloads(fig),
        "gallery": f"{GALLERY}/#{fig.get('slug')}",
    }


def relation_line(row: dict) -> str:
    variants = row.get("variants") or []
    if variants:
        parts = []
        for item in variants:
            label = item.get("variant_label")
            slug = item.get("slug")
            parts.append(f"{slug} ({label})" if label else str(slug))
        return "variants: " + ", ".join(parts)
    if row.get("variant_of"):
        return f"variant_of: {row['variant_of']}"
    return "variants: none"


def format_text(rows: list[dict]) -> str:
    blocks = []
    for row in rows:
        lines = [
            f"slug: {row['slug']}",
            f"title: {row['title']} / {row['title_zh']}",
            f"path: {row['path']}",
            relation_line(row),
        ]
        if row.get("question"):
            lines.append(f"question: {row['question']}")
        facets = []
        if row.get("domains"):
            facets.append("domains=" + ",".join(row["domains"]))
        if row.get("data_shapes"):
            facets.append("data_shapes=" + ",".join(row["data_shapes"]))
        if row.get("chart_family"):
            facets.append("family=" + str(row["chart_family"]))
        if row.get("lang"):
            facets.append("lang=" + str(row["lang"]))
        if row.get("cells"):
            facets.append("cells=" + str(row["cells"]))
        if facets:
            lines.append("facets: " + " ".join(facets))
        if row.get("alternatives"):
            bits = []
            for item in row["alternatives"]:
                slug = item.get("slug")
                when = item.get("when")
                bits.append(f"{slug} ({when})" if when else str(slug))
            lines.append("alternatives: " + "; ".join(bits))
        columns = row["data_columns"]
        if columns:
            lines.append("columns:")
            for key, desc in columns.items():
                lines.append(f"  {key}: {desc}")
        else:
            lines.append("columns: none")
        lines.append(f"run: {row['run']}")
        if row["downloads"]:
            lines.append("raw:")
            for item in row["downloads"]:
                lines.append(f"  {item['name']}: {item['raw']}")
        lines.append(f"gallery: {row['gallery']}")
        blocks.append("\n".join(lines))
    if not blocks:
        return ""
    return "\n\n".join(blocks) + "\n"


def format_json(rows: list[dict]) -> str:
    return json.dumps(rows, ensure_ascii=False, indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Find a paper-viz figure in catalog.json.",
        epilog=(
            "examples:\n"
            "  python3 tools/find_figure.py volcano\n"
            "  python3 tools/find_figure.py 差异基因\n"
            "  python3 tools/find_figure.py 山峦图\n"
            "  python3 tools/find_figure.py --category population-genetics\n"
            "  python3 tools/find_figure.py --domain single-cell --data-shape embedding\n"
            "  python3 tools/find_figure.py --family matrix-heatmap --lang Python\n"
            "  python3 tools/find_figure.py --cells 2x2\n"
            "  python3 tools/find_figure.py --column pvalue\n"
            "  python3 tools/find_figure.py --list-facets\n"
            "  python3 tools/find_figure.py --alternatives ridgeline\n"
            "  python3 tools/find_figure.py --slug volcano --json"
        ),
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument("query", nargs="*", help="keyword matched against slug, titles, tags, aliases, prose, and columns")
    parser.add_argument("--category", default="", help="keep this category only")
    parser.add_argument("--column", default="", help="keep figures that declare this data column")
    parser.add_argument("--slug", default="", help="keep this slug only")
    parser.add_argument("--domain", default="", help="keep figures tagged with this domain")
    parser.add_argument("--data-shape", default="", dest="data_shape", help="keep figures with this data shape")
    parser.add_argument("--family", default="", help="keep this chart family only")
    parser.add_argument("--lang", default="", help="keep R, Python, or drawio figures")
    parser.add_argument("--cells", default="", help="keep this panel grid, e.g. 2x2")
    parser.add_argument("--list-facets", action="store_true", help="print facet values and counts")
    parser.add_argument("--alternatives", default="", help="show alternatives for this slug")
    parser.add_argument("--limit", type=int, default=5, help="maximum hits (default 5)")
    parser.add_argument("--json", action="store_true", dest="as_json", help="print a JSON list")
    return parser


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    args = build_parser().parse_args(argv)
    catalog = load_catalog()
    figures = catalog["figures"]
    if args.list_facets:
        counts = list_facets(figures)
        if args.as_json:
            sys.stdout.write(json.dumps(counts, ensure_ascii=False, indent=2) + "\n")
        else:
            sys.stdout.write(format_facets(counts))
        return 0
    query = " ".join(args.query).strip()
    if args.alternatives:
        slug = args.alternatives.strip()
        hits = search(figures, slug=slug, limit=1)
        if not hits:
            print("no matches", file=sys.stderr)
            return 1
        fig = hits[0]
        rows = [project(fig)]
        by_slug = {item.get("slug"): item for item in figures}
        for alt in fig.get("alternatives") or []:
            other = by_slug.get(alt.get("slug"))
            if other:
                rows.append(project(other))
        sys.stdout.write(format_json(rows) if args.as_json else format_text(rows))
        return 0
    hits = search(
        figures,
        query,
        category=args.category.strip(),
        column=args.column.strip(),
        slug=args.slug.strip(),
        domain=args.domain.strip(),
        data_shape=args.data_shape.strip(),
        family=args.family.strip(),
        lang=args.lang.strip(),
        cells=args.cells.strip(),
        limit=args.limit,
    )
    if not hits:
        print("no matches", file=sys.stderr)
        suggestions = suggest_aliases(figures, query)
        if suggestions:
            print("closest aliases: " + ", ".join(suggestions), file=sys.stderr)
        return 1
    rows = [project(fig) for fig in hits]
    sys.stdout.write(format_json(rows) if args.as_json else format_text(rows))
    return 0


if __name__ == "__main__":
    sys.exit(main())

#!/usr/bin/env python3
"""Scan figures/**/meta.yaml and write catalog.json, docs/catalog.json, README block.

Also rewrites the README figures badge (if present) and docs/llms.txt.

Gallery extras (still keeps the required meta keys):
- variant_of / variant_label on each figure, and variants on each main entry
- task derived from category (heatmap shares 相关/关系 with correlation)
- parameters: top-of-file plot.R assignments before the analysis starts
- canvas: width_mm / height_mm from the last pv_save (or save_base) call
"""
from __future__ import annotations

import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FIGURES = ROOT / "figures"
README = ROOT / "README.md"
DOCS = ROOT / "docs"
PREVIEWS = DOCS / "previews"
GITHUB = "https://github.com/Xuzhen-Li/paper-viz/blob/main"  # files
GITHUB_TREE = "https://github.com/Xuzhen-Li/paper-viz/tree/main"  # directories
RAW = "https://raw.githubusercontent.com/Xuzhen-Li/paper-viz/main"
REQUIRED = (
    "title",
    "title_zh",
    "slug",
    "category",
    "tags",
    "packages",
    "data_columns",
    "when_to_use",
    "customize",
    "lang",
)
CATEGORIES = {
    "distribution",
    "comparison",
    "correlation",
    "composition",
    "heatmap",
    "dimension-reduction",
    "differential-expression",
    "enrichment",
    "population-genetics",
    "genome",
    "phylogeny",
    "network",
    "microbiome-ecology",
    "clinical",
    "layout",
    "schematic",
}
# draw.io templates: catalogued with the figures, shown in their own gallery section.
SCHEMATIC_CATEGORY = "schematic"
TAXONOMY_PATH = ROOT / "catalog" / "taxonomy.yaml"
TAXONOMY_FIELDS = (
    "domains",
    "data_shapes",
    "chart_family",
    "visual_style",
    "aliases",
    "question",
    "alternatives",
    "panels",
)
# Issue #58 still decides which leftover schematic folders stay. Do not index them yet.
SKIP_UNINDEXED_SCHEMATICS = frozenset(
    {
        "active-learning-discovery",
        "agentic-science-framework",
        "ai-scientist-loop",
        "deep-research-stages",
        "dpo-vs-rlhf",
        "event-stream-runtime",
        "genomic-language-model",
        "hierarchical-memory",
        "hypothesis-experiment-loop",
        "literature-agent-tools",
        "multi-agent-topologies",
        "neuro-symbolic-loop",
        "pairformer-diffusion",
        "planner-state-machine",
        "program-search-loop",
        "react-trace-compare",
        "tool-call-filter",
        "tree-of-thoughts",
    }
)
START = "<!-- CATALOG:START -->"
END = "<!-- CATALOG:END -->"
CATEGORY_ZH = {
    "distribution": "分布",
    "comparison": "比较",
    "correlation": "相关",
    "composition": "组成",
    "heatmap": "热图",
    "dimension-reduction": "降维",
    "differential-expression": "差异表达",
    "enrichment": "富集",
    "population-genetics": "群体遗传",
    "genome": "基因组",
    "phylogeny": "系统发育",
    "network": "网络",
    "microbiome-ecology": "微生物与生态",
    "clinical": "临床",
    "layout": "拼图",
    "schematic": "流程图",
}
CATEGORY_ORDER = (
    "distribution",
    "comparison",
    "correlation",
    "composition",
    "heatmap",
    "dimension-reduction",
    "differential-expression",
    "enrichment",
    "population-genetics",
    "genome",
    "phylogeny",
    "network",
    "microbiome-ecology",
    "clinical",
    "layout",
    "schematic",
)
# Task list is the gallery filter. heatmap has no task of its own; those
# matrices sit with correlation under 相关/关系.
CATEGORY_TASK = {
    "comparison": "compare",
    "distribution": "distribution",
    "correlation": "relationship",
    "heatmap": "relationship",
    "composition": "composition",
    "differential-expression": "de",
    "enrichment": "enrichment",
    "dimension-reduction": "ordination",
    "genome": "genome",
    "population-genetics": "popgen",
    "phylogeny": "phylogeny",
    "network": "network",
    "clinical": "clinical",
    "microbiome-ecology": "microbiome",
    "layout": "layout",
    "schematic": "schematic",
}
TASKS = (
    ("compare", "比较组", "Compare groups"),
    ("distribution", "分布", "Distribution"),
    ("relationship", "相关/关系", "Relationship"),
    ("composition", "组成", "Composition"),
    ("de", "差异表达", "Differential expression"),
    ("enrichment", "富集", "Enrichment"),
    ("ordination", "降维", "Dimension reduction"),
    ("genome", "基因组", "Genome"),
    ("popgen", "群体遗传", "Population genetics"),
    ("phylogeny", "系统发育", "Phylogeny"),
    ("network", "网络", "Network"),
    ("clinical", "临床", "Clinical"),
    ("microbiome", "微生物/生态", "Microbiome & ecology"),
    ("layout", "拼图", "Layout"),
    ("schematic", "流程图", "Schematics"),
)
TASK_LABELS = {task_id: (zh, en) for task_id, zh, en in TASKS}
# Audit A merges. Main slug first, then variant chips in this order.
VARIANT_ORDER = {
    "pca-biplot": ("pca-biplot", "pcoa", "nmds"),
    "cleveland-dot": ("cleveland-dot", "dumbbell"),
    "pie": ("pie", "donut"),
    "raincloud": ("raincloud", "violin", "beeswarm", "grouped-boxplot-signif", "split-violin"),
    "bar-grouped": ("bar-grouped", "circular-bar"),
    "parallel-coordinates": ("parallel-coordinates", "radar"),
    "enrichment-dot": ("enrichment-dot", "enrichment-bar"),
    "heatmap": ("heatmap", "circular-heatmap"),
    "selection-scan": ("selection-scan", "window-scan"),
}
PREAMBLE_RE = re.compile(
    r"^(source|library|require|suppressPackageStartupMessages|suppressMessages)\s*\("
)
ASSIGN_RE = re.compile(
    r"^([A-Za-z.][A-Za-z0-9._]*)\s*(<-|<<-|=(?!=))\s*([\s\S]*)$"
)
DATA_LOAD_RE = re.compile(
    r"(^|[^\w.])((utils|data\.table|readr)::)?(read\.csv|read\.csv2|read\.table|read\.delim|read_csv|fread)\s*\("
)
SAVE_FNS = {"pv_save", "save_base", "pv_save_house"}
# pv_save_house(cells = c(w, h) | "WxH"): house grid, same rule as styles/r/theme_house.R —
# 43 mm cell, 3 mm gap, 1-4 cells per side. Canvas per side: 1 / 2 / 3 cells = 43 / 89 / 135 mm
# (span 43 n + 3 (n - 1), no outer margin); 4 cells = 1 + 181 + 1 = 183 mm (double column).
# Old interface, still read: width = "single" (2 cells, 89 mm) | "double" (4 cells, 183 mm);
# pv_save_house() now requires height_mm to be a grid canvas (43, 89, 135 or 183 mm).
HOUSE_WIDTH_MM = {"single": "89", "double": "183"}
HOUSE_CELL_MM, HOUSE_GAP_MM, HOUSE_PAGE_MARGIN_MM, HOUSE_MAX_CELLS = 43, 3, 1, 4


def house_cells_canvas_mm(n: int) -> int:
    return n * HOUSE_CELL_MM + (n - 1) * HOUSE_GAP_MM + (2 * HOUSE_PAGE_MARGIN_MM if n == HOUSE_MAX_CELLS else 0)


def _parse_cells(value: str | None, code: str) -> tuple[int, int] | None:
    """cells literal ("2x1", c(2, 1)) or a top-level `name <- <literal>` it points to."""
    if not value:
        return None
    value = value.strip()
    if re.fullmatch(r"[A-Za-z_.][A-Za-z0-9_.]*", value):
        m = re.search(rf"^{re.escape(value)}\s*(?:<-|=)\s*(.+?)\s*(?:#.*)?$", code, re.M)
        if not m:
            return None
        value = m.group(1)
    m = re.fullmatch(r"[\"']\s*(\d+)\s*[xX\u00d7]\s*(\d+)\s*[\"']", value) or re.fullmatch(
        r"c\(\s*(\d+)L?\s*,\s*(\d+)L?\s*\)", value
    )
    if not m:
        return None
    w, h = int(m.group(1)), int(m.group(2))
    if not (1 <= w <= HOUSE_MAX_CELLS and 1 <= h <= HOUSE_MAX_CELLS):
        return None
    return w, h
# Assignments to these names are the script body, not knobs at the top.
STOP_LHS = {"df", "d", "dat", "data", "p", "p_plot", "wide", "long", "mat"}


def _unquote(value: str) -> str:
    value = value.strip()
    if len(value) >= 2 and value[0] == value[-1] and value[0] in "\"'":
        # YAML single-quoted scalar: '' stands for one '
        return value[1:-1].replace("''", "'") if value[0] == "'" else value[1:-1]
    return value


def parse_meta(text: str) -> dict:
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None
    if yaml is not None:
        data = yaml.safe_load(text)
        if not isinstance(data, dict):
            raise ValueError("meta.yaml root must be a mapping")
        return data
    return _parse_fallback(text)


def load_meta(path: Path) -> dict:
    data = parse_meta(path.read_text(encoding="utf-8"))
    missing = [k for k in REQUIRED if k not in data]
    if missing:
        raise SystemExit(f"{path}: missing {', '.join(missing)}")
    if data["category"] not in CATEGORIES:
        raise SystemExit(f"{path}: illegal category {data['category']}")
    if data["lang"] not in ("R", "Python", "drawio"):
        raise SystemExit(f"{path}: lang must be R, Python, or drawio")
    if (data["lang"] == "drawio") != (data["category"] == SCHEMATIC_CATEGORY):
        raise SystemExit(f"{path}: lang drawio and category schematic go together")
    if not isinstance(data["tags"], list) or not isinstance(data["packages"], list):
        raise SystemExit(f"{path}: tags and packages must be lists")
    if not isinstance(data["data_columns"], dict):
        raise SystemExit(f"{path}: data_columns must be a mapping")
    return data


def _parse_flow_list(value: str):
    """Parse a one-line YAML flow list such as [a, 'b'] or [2, 1]."""
    text = value.strip()
    if not (text.startswith("[") and text.endswith("]")):
        return None
    inner = text[1:-1].strip()
    if not inner:
        return []
    items: list[str] = []
    buf: list[str] = []
    quote = None
    for ch in inner:
        if quote:
            buf.append(ch)
            if ch == quote:
                quote = None
            continue
        if ch in "\"'":
            quote = ch
            buf.append(ch)
            continue
        if ch == ",":
            items.append(_unquote("".join(buf).strip()))
            buf = []
            continue
        buf.append(ch)
    tail = "".join(buf).strip()
    if tail:
        items.append(_unquote(tail))
    return items


def _parse_fallback_value(value: str):
    text = value.strip()
    if text in ("", "{}"):
        return {}
    flow = _parse_flow_list(text)
    if flow is not None:
        return flow
    return _unquote(text)


def _parse_fallback(text: str) -> dict:
    data: dict = {}
    current = None
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        if raw.startswith("  - "):
            data.setdefault(current, [])
            if isinstance(data[current], dict):
                data[current] = []
            data[current].append(_unquote(raw[4:]))
            continue
        if raw.startswith("  "):
            key, _, value = raw.strip().partition(":")
            if not isinstance(data.get(current), dict):
                data[current] = {}
            data[current][_unquote(key)] = _parse_fallback_value(value)
            continue
        key, _, value = raw.partition(":")
        key = key.strip()
        value = value.strip()
        current = key
        data[key] = _parse_fallback_value(value)
    return data


def _opt_str(meta: dict, key: str) -> str | None:
    value = meta.get(key)
    if value is None:
        return None
    text = str(value).strip()
    return text or None


def task_of(category: str) -> str:
    try:
        return CATEGORY_TASK[category]
    except KeyError as exc:
        raise SystemExit(f"no task for category {category}") from exc


def code_rel(fig_dir: Path, meta: dict) -> str:
    if meta["lang"] == "drawio":
        name = "template.drawio"
    elif meta["lang"] == "R" or (fig_dir / "plot.R").exists():
        name = "plot.R" if (fig_dir / "plot.R").exists() else "plot.py"
    else:
        name = "plot.py"
    return str((fig_dir / name).relative_to(ROOT)).replace("\\", "/")


def _collapse(value: str) -> str:
    text = re.sub(r"\s+", " ", value).strip()
    if len(text) > 300:
        return text[:297] + "..."
    return text


def statements(code: str) -> list[str]:
    """Split R source into statements. Comments and strings are respected."""
    out: list[str] = []
    buf: list[str] = []
    depth = 0
    quote = None
    i = 0
    n = len(code)
    while i < n:
        c = code[i]
        if quote:
            buf.append(c)
            if c == "\\":
                if i + 1 < n:
                    buf.append(code[i + 1])
                    i += 2
                    continue
            elif c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'":
            quote = c
            buf.append(c)
            i += 1
            continue
        if c == "#":
            while i < n and code[i] != "\n":
                i += 1
            continue
        if c in "([{":
            depth += 1
            buf.append(c)
            i += 1
            continue
        if c in ")]}":
            depth = max(0, depth - 1)
            buf.append(c)
            i += 1
            continue
        if c in "\n;" and depth == 0:
            stmt = "".join(buf).strip()
            if stmt:
                out.append(stmt)
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        out.append(tail)
    return out


def _is_knob(stmt: str) -> tuple[str, str] | None:
    """Return (name, value) for a top-of-file knob, or None to stop the block."""
    if PREAMBLE_RE.match(stmt):
        return ("", "")
    match = ASSIGN_RE.match(stmt)
    if not match:
        return None
    name, _op, value = match.group(1), match.group(2), match.group(3).strip()
    if name in {".", "..."} or name in STOP_LHS:
        return None
    if re.match(r"^function\s*\(", value):
        return None
    if DATA_LOAD_RE.search(value) or "ggplot" in value or "pv_save" in value:
        return None
    return name, _collapse(value)


def parse_parameters(code: str) -> list[dict]:
    """Assignment lines at the top of plot.R.

    Blank lines and comments are ignored. source() / library() preamble is
    skipped so the knobs after the style include are visible. The block ends
    at the first statement that is not one of those assignments (including
    read.csv and the ggplot object).
    """
    params: list[dict] = []
    for stmt in statements(code):
        knob = _is_knob(stmt)
        if knob is None:
            break
        name, value = knob
        if not name:
            continue
        params.append({"name": name, "value": value})
    return params


def _read_balanced(code: str, i: int) -> tuple[str, int]:
    """code[i] is '('. Return the inside and the index after the close."""
    i += 1
    start = i
    depth = 1
    quote = None
    n = len(code)
    while i < n:
        c = code[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'":
            quote = c
            i += 1
            continue
        if c == "#":
            nl = code.find("\n", i)
            i = n if nl < 0 else nl
            continue
        if c == "(":
            depth += 1
        elif c == ")":
            depth -= 1
            if depth == 0:
                return code[start:i], i + 1
        i += 1
    return code[start:], n


def _find_calls(code: str, names: set[str]) -> list[str]:
    found: list[str] = []
    i = 0
    n = len(code)
    quote = None
    while i < n:
        c = code[i]
        if quote:
            if c == "\\":
                i += 2
                continue
            if c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'":
            quote = c
            i += 1
            continue
        if c == "#":
            nl = code.find("\n", i)
            i = n if nl < 0 else nl + 1
            continue
        if c.isalpha() or c in "._":
            j = i + 1
            while j < n and (code[j].isalnum() or code[j] in "._"):
                j += 1
            name = code[i:j]
            k = j
            while k < n and code[k] in " \t\r\n":
                k += 1
            if name in names and k < n and code[k] == "(":
                args, end = _read_balanced(code, k)
                found.append(args)
                i = end
                continue
            i = j
            continue
        i += 1
    return found


def _split_args(args: str) -> list[str]:
    parts: list[str] = []
    buf: list[str] = []
    depth = 0
    quote = None
    i = 0
    while i < len(args):
        c = args[i]
        if quote:
            buf.append(c)
            if c == "\\":
                if i + 1 < len(args):
                    buf.append(args[i + 1])
                    i += 2
                    continue
            elif c == quote:
                quote = None
            i += 1
            continue
        if c in "\"'":
            quote = c
            buf.append(c)
            i += 1
            continue
        if c == "#":
            while i < len(args) and args[i] != "\n":
                i += 1
            continue
        if c in "([{":
            depth += 1
        elif c in ")]}":
            depth = max(0, depth - 1)
        if c == "," and depth == 0:
            parts.append("".join(buf).strip())
            buf = []
            i += 1
            continue
        buf.append(c)
        i += 1
    tail = "".join(buf).strip()
    if tail:
        parts.append(tail)
    return parts


def _named_arg(args: str, name: str) -> str | None:
    prefix = name + "="
    for part in _split_args(args):
        compact = re.sub(r"\s+", "", part[: len(name) + 8])
        if compact.startswith(prefix) or re.match(rf"^{name}\s*=", part):
            value = re.split(r"=", part, maxsplit=1)[1]
            return _collapse(value)
    return None


def _numeric_mm(value: str | None) -> bool:
    return bool(value) and bool(re.fullmatch(r"\d+(?:\.\d+)?", value or ""))


def parse_canvas(code: str) -> dict | None:
    """Last pv_save / save_base / pv_save_house call that sets width_mm (or width) / height_mm."""
    calls = _find_calls(code, SAVE_FNS)
    width = height = None
    cells = None
    for args in calls:
        got_cells = _parse_cells(_named_arg(args, "cells"), code)
        if got_cells:
            cells = got_cells
            width, height = (str(house_cells_canvas_mm(n)) for n in got_cells)
            continue
        got_w = _named_arg(args, "width_mm")
        if got_w is None:
            house_w = _named_arg(args, "width")
            if house_w is not None:
                house_w = _unquote(house_w)
                got_w = HOUSE_WIDTH_MM.get(house_w, house_w)
        got_h = _named_arg(args, "height_mm")
        if got_w is None and got_h is None:
            continue
        width, height = got_w, got_h
        cells = None
    if width is None and height is None:
        return None
    if _numeric_mm(width) and _numeric_mm(height):
        label = f"{width} × {height} mm"
    else:
        label = f"{width or '?'} × {height or '?'} mm"
    if cells:
        label += f" ({cells[0]}×{cells[1]} cells)"
        return {"width_mm": width, "height_mm": height, "label": label, "cells": f"{cells[0]}x{cells[1]}"}
    return {"width_mm": width, "height_mm": height, "label": label}


def _indent_of(line: str) -> int:
    return len(line) - len(line.lstrip(" "))


def _parse_yaml_scalar(value: str):
    text = value.strip()
    if text in ("", "~", "null", "Null", "NULL"):
        return None
    if text in ("[]",):
        return []
    if text in ("{}",):
        return {}
    if text in ("true", "True", "TRUE"):
        return True
    if text in ("false", "False", "FALSE"):
        return False
    if re.fullmatch(r"-?\d+", text):
        return int(text)
    return _unquote(text)


def parse_indented_yaml(text: str):
    """Parse the indented mapping/list subset used by catalog/taxonomy.yaml."""
    lines = []
    for raw in text.splitlines():
        if not raw.strip() or raw.lstrip().startswith("#"):
            continue
        lines.append(raw.rstrip())
    if not lines:
        return {}

    def parse_block(index: int, indent: int):
        if index >= len(lines):
            return None, index
        current = lines[index]
        current_indent = _indent_of(current)
        if current_indent < indent:
            return None, index
        stripped = current.lstrip(" ")
        if stripped.startswith("- "):
            items = []
            while index < len(lines):
                line = lines[index]
                line_indent = _indent_of(line)
                if line_indent < indent:
                    break
                body = line.lstrip(" ")
                if line_indent != indent or not body.startswith("- "):
                    break
                rest = body[2:]
                index += 1
                quoted = rest[:1] in "\"'"
                mapping_item = (not quoted) and (
                    (rest.endswith(":") and ": " not in rest)
                    or (
                        ": " in rest
                        and bool(re.fullmatch(r"[A-Za-z_][A-Za-z0-9_-]*", rest.split(":", 1)[0].strip()))
                    )
                )
                if rest == "" or (mapping_item and rest.endswith(":") and ": " not in rest):
                    key = rest[:-1].strip() if rest.endswith(":") else ""
                    if key:
                        child, index = parse_block(index, indent + 2)
                        items.append({key: child if child is not None else {}})
                    else:
                        child, index = parse_block(index, indent + 2)
                        items.append({} if child is None else child)
                    continue
                if mapping_item:
                    key, _, value = rest.partition(":")
                    item = {key.strip(): _parse_yaml_scalar(value) if value.strip() else None}
                    if index < len(lines) and _indent_of(lines[index]) > indent:
                        nested, index = parse_block(index, indent + 2)
                        if isinstance(nested, dict):
                            if item[key.strip()] is None:
                                item[key.strip()] = nested
                            else:
                                item.update(nested)
                        elif nested is not None:
                            item[key.strip()] = nested
                    items.append(item)
                    continue
                items.append(_parse_yaml_scalar(rest))
            return items, index
        mapping = {}
        while index < len(lines):
            line = lines[index]
            line_indent = _indent_of(line)
            if line_indent < indent:
                break
            if line_indent > indent:
                raise ValueError(f"unexpected indent: {line}")
            body = line.lstrip(" ")
            if body.startswith("- "):
                break
            key, _, value = body.partition(":")
            key = key.strip()
            index += 1
            if value.strip():
                mapping[key] = _parse_yaml_scalar(value)
                continue
            if index < len(lines) and _indent_of(lines[index]) > indent:
                child, index = parse_block(index, _indent_of(lines[index]))
                mapping[key] = [] if child is None else child
            else:
                mapping[key] = {}
        return mapping, index

    data, _ = parse_block(0, _indent_of(lines[0]))
    return data


def load_taxonomy(path: Path = TAXONOMY_PATH) -> dict:
    if not path.exists():
        raise SystemExit(f"missing {path}")
    text = path.read_text(encoding="utf-8")
    try:
        import yaml  # type: ignore
    except ImportError:
        yaml = None
    data = yaml.safe_load(text) if yaml is not None else parse_indented_yaml(text)
    if not isinstance(data, dict) or not isinstance(data.get("figures"), dict):
        raise SystemExit(f"{path}: expected vocab and figures mappings")
    return data


def _as_str_list(value) -> list[str]:
    if value is None:
        return []
    if isinstance(value, str):
        text = value.strip()
        return [text] if text else []
    if isinstance(value, (list, tuple)):
        return [str(item).strip() for item in value if str(item).strip()]
    return [str(value).strip()]


def _as_alternatives(value) -> list[dict]:
    rows = []
    for item in value or []:
        if isinstance(item, dict):
            slug = str(item.get("slug") or "").strip()
            when = str(item.get("when") or "").strip()
            if slug:
                rows.append({"slug": slug, "when": when})
        elif str(item).strip():
            rows.append({"slug": str(item).strip(), "when": ""})
    return rows


def apply_taxonomy(figures: list[dict], taxonomy: dict | None = None) -> dict:
    taxonomy = taxonomy if taxonomy is not None else load_taxonomy()
    mapping = taxonomy.get("figures") or {}
    vocab = taxonomy.get("vocab") or {}
    allowed = {
        "domains": {item["id"] for item in vocab.get("domains") or [] if isinstance(item, dict) and item.get("id")},
        "data_shapes": {item["id"] for item in vocab.get("data_shapes") or [] if isinstance(item, dict) and item.get("id")},
        "chart_families": {item["id"] for item in vocab.get("chart_families") or [] if isinstance(item, dict) and item.get("id")},
        "visual_styles": {item["id"] for item in vocab.get("visual_styles") or [] if isinstance(item, dict) and item.get("id")},
    }
    by_slug = {row["slug"]: row for row in figures}
    missing = [row["slug"] for row in figures if row["slug"] not in mapping]
    if missing:
        raise SystemExit("taxonomy.yaml missing slugs: " + ", ".join(missing[:12]))
    extra = sorted(set(mapping) - set(by_slug) - SKIP_UNINDEXED_SCHEMATICS)
    if extra:
        raise SystemExit("taxonomy.yaml has unknown slugs: " + ", ".join(extra[:12]))
    for row in figures:
        entry = mapping[row["slug"]] or {}
        domains = _as_str_list(entry.get("domains"))
        shapes = _as_str_list(entry.get("data_shapes"))
        family = str(entry.get("chart_family") or "").strip()
        styles = _as_str_list(entry.get("visual_style"))
        aliases = _as_str_list(entry.get("aliases"))
        question = str(entry.get("question") or "").strip()
        alternatives = _as_alternatives(entry.get("alternatives"))
        try:
            panels = int(entry.get("panels") or 1)
        except (TypeError, ValueError) as exc:
            raise SystemExit(f"{row['slug']}: panels must be an integer") from exc
        if allowed["domains"] and any(item not in allowed["domains"] for item in domains):
            raise SystemExit(f"{row['slug']}: unknown domain in {domains}")
        if allowed["data_shapes"] and any(item not in allowed["data_shapes"] for item in shapes):
            raise SystemExit(f"{row['slug']}: unknown data_shape in {shapes}")
        if allowed["chart_families"] and family not in allowed["chart_families"]:
            raise SystemExit(f"{row['slug']}: unknown chart_family {family}")
        if allowed["visual_styles"] and any(item not in allowed["visual_styles"] for item in styles):
            raise SystemExit(f"{row['slug']}: unknown visual_style in {styles}")
        if not domains or not shapes or not family or not question:
            raise SystemExit(f"{row['slug']}: taxonomy needs domains, data_shapes, chart_family, and question")
        for alt in alternatives:
            if alt["slug"] not in by_slug:
                raise SystemExit(f"{row['slug']}: alternative {alt['slug']} is not in the catalog")
        row["domains"] = domains
        row["data_shapes"] = shapes
        row["chart_family"] = family
        row["visual_style"] = styles
        row["aliases"] = aliases
        row["question"] = question
        row["alternatives"] = alternatives
        row["panels"] = panels
        row["indexed"] = True
    return taxonomy


def cells_tuple(value) -> tuple[int, int] | None:
    if value is None or value == "":
        return None
    if isinstance(value, (list, tuple)) and len(value) == 2:
        try:
            w, h = int(value[0]), int(value[1])
        except (TypeError, ValueError):
            return None
        if 1 <= w <= HOUSE_MAX_CELLS and 1 <= h <= HOUSE_MAX_CELLS:
            return w, h
        return None
    return _parse_cells(str(value), "")


def canvas_from_cells(cells: tuple[int, int]) -> dict:
    width, height = (str(house_cells_canvas_mm(n)) for n in cells)
    return {
        "width_mm": width,
        "height_mm": height,
        "label": f"{width} × {height} mm ({cells[0]}×{cells[1]} cells)",
        "cells": f"{cells[0]}x{cells[1]}",
    }


def parse_python_cells(code: str, meta: dict) -> tuple[int, int] | None:
    got = cells_tuple(meta.get("cells"))
    if got:
        return got
    patterns = (
        r"""(?:^|\n)\s*(?:cells|CELLS)\s*=\s*['\"]\s*(\d+)\s*[xX×]\s*(\d+)\s*['\"]""",
        r"""(?:^|\n)\s*(?:cells|CELLS)\s*=\s*[\(\[]\s*(\d+)\s*,\s*(\d+)\s*[\)\]]""",
        r"""(?:house_figure|save_house)\([^)]*cells\s*=\s*['\"]\s*(\d+)\s*[xX×]\s*(\d+)\s*['\"]""",
        r"""(?:house_figure|save_house)\([^)]*cells\s*=\s*[\(\[]\s*(\d+)\s*,\s*(\d+)\s*[\)\]]""",
    )
    for pattern in patterns:
        match = re.search(pattern, code)
        if match:
            w, h = int(match.group(1)), int(match.group(2))
            if 1 <= w <= HOUSE_MAX_CELLS and 1 <= h <= HOUSE_MAX_CELLS:
                return w, h
    return None


def resolve_canvas(fig_dir: Path, meta: dict, code_text: str, rel_code: str) -> tuple[list[dict], dict | None]:
    parameters, canvas = _script_meta(code_text, rel_code)
    cells = None
    if canvas and canvas.get("cells"):
        return parameters, canvas
    cells = cells_tuple(meta.get("cells"))
    if cells is None and rel_code.endswith(".py"):
        cells = parse_python_cells(code_text, meta)
    if cells is None and canvas:
        return parameters, canvas
    if cells is None:
        return parameters, canvas
    filled = canvas_from_cells(cells)
    if canvas:
        filled["width_mm"] = canvas.get("width_mm") or filled["width_mm"]
        filled["height_mm"] = canvas.get("height_mm") or filled["height_mm"]
    return parameters, filled


def check_index_coverage(figures: list[dict]) -> None:
    indexed = {row["slug"] for row in figures}
    omitted_data: list[str] = []
    omitted_schematic: list[str] = []
    for path in sorted(FIGURES.glob("*/*/meta.yaml")):
        slug = path.parent.name
        if slug in indexed:
            continue
        meta = load_meta(path)
        if meta["category"] == SCHEMATIC_CATEGORY or meta["lang"] == "drawio":
            omitted_schematic.append(slug)
        else:
            omitted_data.append(f"{path.parent.relative_to(ROOT)} ({slug})")
    if omitted_data:
        raise SystemExit(
            "data-plot directories with meta.yaml omitted from catalog.json: " + ", ".join(omitted_data)
        )
    if omitted_schematic:
        print(
            "warn: schematic directories omitted from catalog.json: " + ", ".join(omitted_schematic),
            file=sys.stderr,
        )


def search_text(row: dict) -> str:
    columns: list[str] = []
    for key, value in row["data_columns"].items():
        columns.append(str(key))
        columns.append(str(value))
    alt_bits = []
    for item in row.get("alternatives") or []:
        alt_bits.append(str(item.get("slug") or ""))
        alt_bits.append(str(item.get("when") or ""))
    parts = [
        row["title"],
        row["title_zh"],
        row["slug"],
        row.get("variant_label") or "",
        row["category"],
        CATEGORY_ZH.get(row["category"], ""),
        row["task"],
        row["task_zh"],
        row["task_en"],
        row["when_to_use"],
        row["customize"],
        row.get("question") or "",
        " ".join(str(tag) for tag in row["tags"]),
        " ".join(str(alias) for alias in row.get("aliases") or []),
        " ".join(str(item) for item in row.get("domains") or []),
        " ".join(str(item) for item in row.get("data_shapes") or []),
        str(row.get("chart_family") or ""),
        " ".join(str(item) for item in row.get("visual_style") or []),
        " ".join(alt_bits),
        " ".join(columns),
    ]
    return "\n".join(parts).lower()


def downloads_for(fig_dir: Path, rel_dir: str, lang: str) -> list[dict]:
    if lang == "drawio":
        names = ["template.drawio", "figure.svg"]
    else:
        names = ["plot.R", "plot.py", "data.csv", "make_data.R", "make_data.py"]
        for path in sorted(fig_dir.glob("data*.csv")):
            if path.name not in names:
                names.append(path.name)
    found = []
    for name in names:
        if (fig_dir / name).exists():
            rel = f"{rel_dir}/{name}"
            found.append(
                {
                    "name": name,
                    "path": rel,
                    "raw": f"{RAW}/{rel}",
                    "github": f"{GITHUB}/{rel}",
                }
            )
    return found


def _script_meta(code_text: str, rel_code: str) -> tuple[list[dict], dict | None]:
    if not rel_code.endswith(".R"):
        return [], None
    try:
        return parse_parameters(code_text), parse_canvas(code_text)
    except Exception as exc:  # a sibling worker may be mid-write
        print(f"warn parse {rel_code}: {exc}", file=sys.stderr)
        return [], None


RASTER_IN_SVG_RE = re.compile(r"<image\b|data:image/|<foreignObject\b")


def check_vector_svg(svg: Path) -> None:
    """figure.svg must be vector with native text: no embedded bitmaps, no HTML labels."""
    hit = RASTER_IN_SVG_RE.search(svg.read_text(encoding="utf-8"))
    if hit:
        raise SystemExit(f"{svg}: {hit.group(0)} found; labels must be native SVG text")


def is_schematic(row: dict) -> bool:
    return row["category"] == SCHEMATIC_CATEGORY


def build() -> list[dict]:
    metas = sorted(FIGURES.glob("*/*/meta.yaml"))
    if not metas:
        raise SystemExit("no figures/**/meta.yaml")
    figures = []
    seen = set()
    PREVIEWS.mkdir(parents=True, exist_ok=True)
    for path in metas:
        meta = load_meta(path)
        slug = str(meta["slug"])
        if slug in SKIP_UNINDEXED_SCHEMATICS:
            continue
        if slug in seen:
            raise SystemExit(f"duplicate slug {slug}")
        seen.add(slug)
        fig_dir = path.parent
        if slug != fig_dir.name:
            raise SystemExit(f"{path}: slug {slug} != directory {fig_dir.name}")
        preview = fig_dir / "preview.png"
        if not preview.exists():
            raise SystemExit(f"missing {preview}")
        if meta["lang"] == "drawio":
            for name in ("template.drawio", "figure.svg"):
                if not (fig_dir / name).exists():
                    raise SystemExit(f"missing {fig_dir / name}")
            check_vector_svg(fig_dir / "figure.svg")
            rel_data = None
            rel_data_files: list[str] = []
        else:
            data_files = sorted(fig_dir.glob("data*.csv"))
            if not data_files:
                raise SystemExit(f"missing data csv in {fig_dir}")
            rel_data_files = [str(p.relative_to(ROOT)).replace("\\", "/") for p in data_files]
            preferred = fig_dir / "data.csv"
            rel_data = (
                str(preferred.relative_to(ROOT)).replace("\\", "/")
                if preferred.exists()
                else rel_data_files[0]
            )
        rel_preview = str(preview.relative_to(ROOT)).replace("\\", "/")
        rel_code = code_rel(fig_dir, meta)
        rel_dir = str(fig_dir.relative_to(ROOT)).replace("\\", "/")
        code_text = (ROOT / rel_code).read_text(encoding="utf-8")
        shutil.copyfile(preview, PREVIEWS / f"{slug}.png")
        py = fig_dir / "plot.py"
        task_id = task_of(str(meta["category"]))
        task_zh, task_en = TASK_LABELS[task_id]
        parameters, canvas = resolve_canvas(fig_dir, meta, code_text, rel_code)
        variant_of = _opt_str(meta, "variant_of")
        if variant_of == slug:
            raise SystemExit(f"{slug}: variant_of cannot point at itself")
        figures.append(
            {
                "title": meta["title"],
                "title_zh": meta["title_zh"],
                "slug": slug,
                "category": meta["category"],
                "tags": [str(tag) for tag in meta["tags"]],
                "packages": list(meta["packages"]),
                "data_columns": {str(k): str(v) for k, v in dict(meta["data_columns"]).items()},
                "when_to_use": meta["when_to_use"],
                "customize": meta["customize"],
                "lang": meta["lang"],
                "task": task_id,
                "task_zh": task_zh,
                "task_en": task_en,
                "variant_of": variant_of,
                "variant_label": _opt_str(meta, "variant_label"),
                "variants": [],
                "parameters": parameters,
                "canvas": canvas,
                "downloads": downloads_for(fig_dir, rel_dir, str(meta["lang"])),
                "dir": rel_dir,
                "preview": rel_preview,
                "docs_preview": f"previews/{slug}.png",
                "code": rel_code,
                "data": rel_data,
                "data_files": rel_data_files,
                "code_python": (
                    str(py.relative_to(ROOT)).replace("\\", "/") if py.exists() and rel_code.endswith(".R") else None
                ),
                "github_code": f"{GITHUB}/{rel_code}",
                "github_data": f"{GITHUB}/{rel_data}" if rel_data else None,
                "github_dir": f"{GITHUB_TREE}/{rel_dir}",
                "code_text": code_text,
            }
        )
    by_slug = {row["slug"]: row for row in figures}
    children: dict[str, list[dict]] = {}
    for row in figures:
        parent = row["variant_of"]
        if not parent:
            continue
        if parent not in by_slug:
            raise SystemExit(f"{row['slug']}: variant_of {parent} does not exist")
        if by_slug[parent]["variant_of"]:
            raise SystemExit(f"{row['slug']}: variant chain via {parent}")
        if not row["variant_label"]:
            raise SystemExit(f"{row['slug']}: missing variant_label")
        children.setdefault(parent, []).append(row)
    for parent, kids in children.items():
        if not by_slug[parent]["variant_label"]:
            raise SystemExit(f"{parent}: main figure missing variant_label")
        order = VARIANT_ORDER.get(parent)
        wanted = set(order) if order else None
        got = {parent} | {kid["slug"] for kid in kids}
        if wanted is not None and got != wanted:
            raise SystemExit(f"{parent}: variants {sorted(got)} != {sorted(wanted)}")
        sequence = list(order) if order else [parent] + sorted(kid["slug"] for kid in kids)
        members = [by_slug[slug] for slug in sequence]
        by_slug[parent]["variants"] = [
            {
                "slug": member["slug"],
                "variant_label": member["variant_label"],
                "title": member["title"],
                "title_zh": member["title_zh"],
                "docs_preview": member["docs_preview"],
            }
            for member in members
        ]
    missing_groups = [slug for slug in VARIANT_ORDER if slug not in children]
    if missing_groups:
        raise SystemExit(f"missing variant groups: {', '.join(missing_groups)}")
    taxonomy = apply_taxonomy(figures)
    for row in figures:
        row["search_text"] = search_text(row)
    figures.sort(key=lambda row: (row["category"], row["slug"]))
    check_index_coverage(figures)
    build.taxonomy = taxonomy  # type: ignore[attr-defined]
    return figures


# Slugs that always get a README thumbnail, even beyond the first four of their category.
README_PINNED = {"house-mosaic-transcriptome", "house-area-scenarios", "house-point-series"}


def render_readme(figures: list[dict]) -> str:
    counts: dict[str, int] = {}
    for row in figures:
        counts[row["category"]] = counts.get(row["category"], 0) + 1
    lines = ["", f"共 {len(figures)} 张。", "", "| 分类 | 中文 | 数量 |", "|------|------|------|"]
    present = [cat for cat in CATEGORY_ORDER if counts.get(cat)]
    for cat in present:
        lines.append(f"| `{cat}` | {CATEGORY_ZH[cat]} | {counts[cat]} |")
    lines.append("")
    for cat in present:
        rows = [row for row in figures if row["category"] == cat]
        lines.append(f"### {CATEGORY_ZH[cat]} `{cat}`（{len(rows)}）")
        lines.append("")
        shown = [row for i, row in enumerate(rows) if i < 4 or row["slug"] in README_PINNED]
        for row in shown:
            lines.append(
                f'<img src="{row["preview"]}" width="200" alt="{row["title_zh"]}">'
            )
        lines.append("")
    return "\n".join(lines)


def rewrite_readme(block: str) -> None:
    text = README.read_text(encoding="utf-8")
    if START not in text or END not in text:
        raise SystemExit("README missing CATALOG markers")
    pre, rest = text.split(START, 1)
    _, post = rest.split(END, 1)
    README.write_text(pre + START + "\n" + block + END + post, encoding="utf-8")
    chinese = ROOT / "README.zh.md"
    if chinese.exists():
        zh = chinese.read_text(encoding="utf-8")
        if START in zh and END in zh:
            zh_pre, rest = zh.split(START, 1)
            _, zh_post = rest.split(END, 1)
            chinese.write_text(zh_pre + START + "\n" + block + END + zh_post, encoding="utf-8")


def self_check() -> None:
    sample = """
# comment
source("../../../styles/r/theme_viz.R")
library(patchwork)

lfc_cut <- 1
p_cut <- 0.01

df <- utils::read.csv("data.csv", stringsAsFactors = FALSE)
df$nlp <- -log10(df$pvalue)
"""
    names = [item["name"] for item in parse_parameters(sample)]
    if names != ["lfc_cut", "p_cut"]:
        raise SystemExit(f"param fixture {names}")
    sample_if = """
source("../../../styles/r/theme_viz.R")
view <- "expression"
show_annotation <- TRUE
if (view == "module-trait") {
  pv_save(p, "figure", width_mm = 110, height_mm = 70)
}
pv_save(p, "figure", width_mm = 183, height_mm = 150)
"""
    if [item["name"] for item in parse_parameters(sample_if)] != ["view", "show_annotation"]:
        raise SystemExit("if-block fixture")
    for code, want in (
        ('pv_save_house(p, "figure", cells = "1x1")\n', ("43", "43", "1x1")),
        ('pv_save_house(p, "figure", cells = "2x1")\n', ("89", "43", "2x1")),
        ('pv_save_house(p, "figure", cells = "3x1")\n', ("135", "43", "3x1")),
        ('pv_save_house(p, "figure", cells = "4x2")\n', ("183", "89", "4x2")),
        ('pv_save_house(p, "figure", cells = c(4, 3))\n', ("183", "135", "4x3")),
        ('cells <- c(1, 2)    # grid\npv_save_house(p, "figure", cells = cells)\n', ("43", "89", "1x2")),
    ):
        got = parse_canvas(code)
        if not got or (got["width_mm"], got["height_mm"], got.get("cells")) != want:
            raise SystemExit(f"house cells canvas fixture {code!r}: {got}")
    house = parse_canvas('pv_save_house(p, "figure", cells = "2x2")\n')
    if not house or house["label"] != "89 × 89 mm (2×2 cells)" or house.get("cells") != "2x2":
        raise SystemExit(f"house canvas fixture {house}")
    canvas = parse_canvas(sample_if)
    if not canvas or canvas["label"] != "183 × 150 mm":
        raise SystemExit(f"canvas fixture {canvas}")
    expr = 'pv_save(p, "figure", width_mm = if (nlevels(df$method) > 1) 140 else 89, height_mm = 72)\n'
    got = parse_canvas(expr)
    if not got or got["height_mm"] != "72" or "if" not in (got["width_mm"] or ""):
        raise SystemExit(f"expr canvas {got}")
    nested = 'pv_save(p, "figure", width_mm = 183, height_mm = if (layout %in% c("circular", "fan")) 160 else h)\n'
    nested_canvas = parse_canvas(nested)
    if not nested_canvas or nested_canvas["width_mm"] != "183" or "circular" not in (nested_canvas["height_mm"] or ""):
        raise SystemExit(f"nested canvas {nested_canvas}")
    base = "save_base(draw, width_mm = 140, height_mm = 140)\n"
    if parse_canvas(base)["label"] != "140 × 140 mm":
        raise SystemExit("save_base canvas")
    knobs = """
source("x")
stage_levels <- c(
  "Baseline",
  "Week 12"
)
use_arrow <- TRUE
df <- read.csv("data.csv")
p <- ggplot2::ggplot(df)
"""
    knob_names = [item["name"] for item in parse_parameters(knobs)]
    if knob_names != ["stage_levels", "use_arrow"]:
        raise SystemExit(f"multiline knobs {knob_names}")
    if task_of("heatmap") != "relationship" or task_of("comparison") != "compare":
        raise SystemExit("task map")
    if task_of("genome") != "genome" or task_of("layout") != "layout" or TASK_LABELS["de"][0] != "差异表达":
        raise SystemExit("task labels")
    if task_of("schematic") != "schematic" or CATEGORY_ORDER[-1] != SCHEMATIC_CATEGORY:
        raise SystemExit("task labels")
    for plot in FIGURES.glob("*/*/plot.R"):
        text = plot.read_text(encoding="utf-8")
        parse_parameters(text)
        parse_canvas(text)


def assert_catalog(figures: list[dict]) -> None:
    by_slug = {row["slug"]: row for row in figures}
    hits = {row["slug"] for row in figures if "差异基因" in row["search_text"]}
    missing = {"volcano", "ma-plot"} - hits
    if missing:
        raise SystemExit(f"search 差异基因 missing {sorted(missing)}")
    alias_hits = {row["slug"] for row in figures if "山峦图" in row["search_text"]}
    if "ridgeline" not in alias_hits:
        raise SystemExit("search 山峦图 missing ridgeline")
    if "raincloud" not in {row["slug"] for row in figures if "雨云图" in row["search_text"]}:
        raise SystemExit("search 雨云图 missing raincloud")
    if "mantel-plot" not in {row["slug"] for row in figures if "曼特尔检验" in row["search_text"]}:
        raise SystemExit("search 曼特尔检验 missing mantel-plot")
    if "alluvial" not in {row["slug"] for row in figures if "桑基图" in row["search_text"]}:
        raise SystemExit("search 桑基图 missing alluvial")
    for slug in (
        "forest-with-table",
        "km-risk-table",
        "raincloud-paired",
        "spatial-spot-map",
        "ld-triangle",
        "gwas-regional",
        "enrichment-network",
        "joint-sfs",
    ):
        if slug not in {row["slug"] for row in figures}:
            raise SystemExit(f"unindexed data plot still missing: {slug}")
    for slug in SKIP_UNINDEXED_SCHEMATICS:
        if slug in {row["slug"] for row in figures}:
            raise SystemExit(f"schematic {slug} should stay unindexed until issue #58")
    mains = [row for row in figures if not row["variant_of"]]
    children = [row for row in figures if row["variant_of"]]
    if len(mains) + len(children) != len(figures):
        raise SystemExit("card count")
    if len(children) != sum(len(order) - 1 for order in VARIANT_ORDER.values()):
        raise SystemExit(f"expected variant count, got {len(children)}")
    labels = [item["variant_label"] for item in by_slug["pca-biplot"]["variants"]]
    if labels != ["PCA", "PCoA", "NMDS"]:
        raise SystemExit(f"pca chips {labels}")
    if by_slug["pcoa"]["variant_of"] != "pca-biplot":
        raise SystemExit("pcoa parent")
    volcano = by_slug["volcano"]
    if not isinstance(volcano["parameters"], list):
        raise SystemExit("parameters type")
    if "pv_save" in volcano["code_text"] and not (volcano.get("canvas") or {}).get("width_mm"):
        raise SystemExit("volcano canvas")
    for row in figures:
        if is_schematic(row) and (row["variant_of"] or row["variants"]):
            raise SystemExit(f"{row['slug']}: schematics have no variants")
        if is_schematic(row) and row["data"]:
            raise SystemExit(f"{row['slug']}: schematic with data csv")
    joined = "\n".join(row["search_text"] for row in figures if row["slug"] in {"pca-biplot", "pcoa", "nmds"})
    if "pcoa" not in joined:
        raise SystemExit("variant search text")


BADGE_RE = re.compile(r"(https://img\.shields\.io/badge/figures-)\d+")
GALLERY_PAGE = "https://xuzhen-li.github.io/paper-viz"


def rewrite_badge(figure_count: int, readme: Path = README) -> bool:
    """Update the shields.io figures badge in the README; return False (no write) when there is none."""
    text = readme.read_text(encoding="utf-8")
    new, n = BADGE_RE.subn(rf"\g<1>{figure_count}", text, count=1)
    if n != 1:
        return False  # the README no longer carries a figures badge (removed on main in 4113ff4)
    readme.write_text(new, encoding="utf-8")
    return True


def render_llms(figures: list[dict]) -> str:
    """Plain-text index: one paragraph, three links, then one line per main figure."""
    paragraph = (
        "paper-viz is a free MIT R library of journal-style scientific figures "
        "with plotting code and synthetic sample data. An AI agent finds a figure "
        "with tools/find_figure.py or catalog.json, copies that folder, replaces "
        "data.csv without renaming the declared columns, edits the parameters at "
        "the top of plot.R, and renders with Rscript. There are also "
        f"{sum(1 for row in figures if is_schematic(row))} draw.io schematics with editable SVG in their own section."
    )
    lines = [
        "# paper-viz",
        "",
        paragraph,
        "",
        f"- [README]({GITHUB}/README.md)",
        f"- [AGENTS.md]({GITHUB}/AGENTS.md)",
        f"- [catalog.json]({RAW}/catalog.json)",
        "",
    ]
    for row in figures:
        if row.get("variant_of"):
            continue
        use = re.sub(r"\s+", " ", str(row["when_to_use"])).strip()
        lines.append(f"- [{row['title']}]({GALLERY_PAGE}/#{row['slug']}): {use}")
    lines.append("")
    return "\n".join(lines)


def write_llms(figures: list[dict]) -> None:
    text = render_llms(figures)
    mains = [row["slug"] for row in figures if not row.get("variant_of")]
    for slug in mains:
        if f"{GALLERY_PAGE}/#{slug}" not in text:
            raise SystemExit(f"llms.txt missing {slug}")
    (DOCS / "llms.txt").write_text(text, encoding="utf-8")


def main() -> None:
    self_check()
    figures = build()
    assert_catalog(figures)
    tasks = [{"id": task_id, "zh": zh, "en": en} for task_id, zh, en in TASKS]
    taxonomy = getattr(build, "taxonomy", None) or load_taxonomy()
    payload = {
        "raw_base": RAW + "/",
        "github_base": GITHUB + "/",
        "tasks": tasks,
        "taxonomy": taxonomy.get("vocab") or {},
        "figures": figures,
    }
    raw = json.dumps(payload, ensure_ascii=False, indent=2) + "\n"
    (ROOT / "catalog.json").write_text(raw, encoding="utf-8")
    DOCS.mkdir(parents=True, exist_ok=True)
    (DOCS / "catalog.json").write_text(raw, encoding="utf-8")
    rewrite_readme(render_readme(figures))
    badge = rewrite_badge(len(figures))
    write_llms(figures)
    cards = sum(1 for row in figures if not row["variant_of"] and not is_schematic(row))
    schematics = sum(1 for row in figures if is_schematic(row))
    print(f"catalog {len(figures)} figures: {len(figures) - schematics} data ({cards} cards), {schematics} schematics")
    if badge:
        print(f"badge figures-{len(figures)}")
    print("wrote docs/llms.txt")


if __name__ == "__main__":
    main()

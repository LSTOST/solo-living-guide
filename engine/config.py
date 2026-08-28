"""Configuration loader and validator for publishing engine books."""
from __future__ import annotations

import re
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any


def _parse_yaml_value(val: str) -> Any:
    val = val.strip()
    if not val:
        return ""
    if (val.startswith('"') and val.endswith('"')) or (val.startswith("'") and val.endswith("'")):
        return val[1:-1]
    if val.lower() == "true":
        return True
    if val.lower() == "false":
        return False
    if val.isdigit():
        return int(val)
    try:
        return float(val)
    except ValueError:
        return val


def parse_simple_yaml(text: str) -> dict[str, Any]:
    """Pure Python lightweight YAML parser for key-values, nested dicts, and lists."""
    try:
        import yaml  # type: ignore
        return yaml.safe_load(text)
    except ImportError:
        pass

    lines = text.splitlines()
    root: dict[str, Any] = {}
    # stack holds (indent, container, key)
    stack: list[tuple[int, Any, str | None]] = [(0, root, None)]

    for raw_line in lines:
        stripped = raw_line.strip()
        if not stripped or stripped.startswith("#"):
            continue

        indent = len(raw_line) - len(raw_line.lstrip(" "))

        # Unwind stack to current indent level
        while len(stack) > 1 and indent < stack[-1][0]:
            stack.pop()

        current_indent, current_container, current_key = stack[-1]

        # List item
        if stripped.startswith("- "):
            item_val = stripped[2:].strip()
            # If current container is a dict and we have a current_key, turn it into a list
            if isinstance(current_container, dict) and current_key is not None:
                new_list: list[Any] = []
                current_container[current_key] = new_list
                current_container = new_list
                # update stack top
                stack[-1] = (current_indent, new_list, current_key)

            if isinstance(current_container, list):
                parsed = _parse_yaml_value(item_val)
                current_container.append(parsed)
            continue

        # Dict key: value
        if ":" in stripped:
            key, _, val = stripped.partition(":")
            key = key.strip()
            val = val.strip()

            if isinstance(current_container, dict):
                if val:
                    current_container[key] = _parse_yaml_value(val)
                else:
                    # New nested structure (dict by default)
                    new_child: dict[str, Any] = {}
                    current_container[key] = new_child
                    stack.append((indent + 2, current_container, key))

    return root


@dataclass
class BookDesign:
    theme: str = "cream"
    page_size: str = "A4"
    font_serif: str = "Noto Serif SC"
    font_sans: str = "Noto Sans SC"
    paper_color: str = "#F7F2E8"
    ink_color: str = "#20352A"
    deep_color: str = "#143D2B"
    muted_color: str = "#6F7D72"
    line_color: str = "#B9C7B6"
    accent_color: str = "#F37021"


@dataclass
class BookConfig:
    book_dir: Path
    id: str
    title: str
    subtitle: str = ""
    version: str = "1.0.0"
    author: str = "知我实验室 / SentioLab"
    publisher: str = "知我实验室"
    license: str = "CC BY-NC-SA 4.0"
    date: str = "2026-08"
    language: str = "zh-CN"
    summary: str = ""
    design: BookDesign = field(default_factory=BookDesign)
    chapters: list[Path] = field(default_factory=list)
    assets_dir: Path | None = None
    cover_image: Path | None = None
    outputs: dict[str, bool] = field(default_factory=lambda: {"pdf": True, "epub": True, "web": True})

    @classmethod
    def load(cls, book_path: str | Path) -> BookConfig:
        book_dir = Path(book_path).resolve()
        yaml_file = book_dir / "book.yaml"
        if not yaml_file.exists():
            raise FileNotFoundError(f"Missing book.yaml in {book_dir}")

        raw = parse_simple_yaml(yaml_file.read_text(encoding="utf-8"))

        design_raw = raw.get("design", {})
        colors = design_raw.get("colors", {}) if isinstance(design_raw, dict) else {}
        design = BookDesign(
            theme=design_raw.get("theme", "cream") if isinstance(design_raw, dict) else "cream",
            page_size=design_raw.get("page_size", "A4") if isinstance(design_raw, dict) else "A4",
            font_serif=design_raw.get("font_serif", "Noto Serif SC") if isinstance(design_raw, dict) else "Noto Serif SC",
            font_sans=design_raw.get("font_sans", "Noto Sans SC") if isinstance(design_raw, dict) else "Noto Sans SC",
            paper_color=colors.get("paper", "#F7F2E8"),
            ink_color=colors.get("ink", "#20352A"),
            deep_color=colors.get("deep", "#143D2B"),
            muted_color=colors.get("muted", "#6F7D72"),
            line_color=colors.get("line", "#B9C7B6"),
            accent_color=colors.get("accent", "#F37021"),
        )

        chapter_paths: list[Path] = []
        raw_chapters = raw.get("chapters", [])
        if isinstance(raw_chapters, list):
            for ch in raw_chapters:
                ch_p = book_dir / str(ch)
                if ch_p.exists():
                    chapter_paths.append(ch_p)
                else:
                    print(f"Warning: Chapter file {ch_p} not found, skipping.")

        assets_d = None
        if "assets_dir" in raw:
            assets_candidate = book_dir / str(raw["assets_dir"])
            if assets_candidate.exists():
                assets_d = assets_candidate

        cover_img_p = None
        if "cover_image" in raw:
            candidate = book_dir / str(raw["cover_image"])
            if candidate.exists():
                cover_img_p = candidate
        elif assets_d and (assets_d / "cover.png").exists():
            cover_img_p = assets_d / "cover.png"

        return cls(
            book_dir=book_dir,
            id=str(raw.get("id", book_dir.name)),
            title=str(raw.get("title", "未命名手册")),
            subtitle=str(raw.get("subtitle", "")),
            version=str(raw.get("version", "1.0.0")),
            author=str(raw.get("author", "知我实验室 / SentioLab")),
            publisher=str(raw.get("publisher", "知我实验室")),
            license=str(raw.get("license", "CC BY-NC-SA 4.0")),
            date=str(raw.get("date", "2026-08")),
            language=str(raw.get("language", "zh-CN")),
            summary=str(raw.get("summary", "")),
            design=design,
            chapters=chapter_paths,
            assets_dir=assets_d,
            cover_image=cover_img_p,
            outputs=raw.get("outputs", {"pdf": True, "epub": True, "web": True}) if isinstance(raw.get("outputs"), dict) else {"pdf": True, "epub": True, "web": True},
        )

"""EPUB3 builder using Pandoc."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from engine.config import BookConfig
from engine.pdf_builder import _clean_reader_markdown


def build_epub(config: BookConfig, output_dir: Path, cover_png: Path | None = None) -> Path:
    """Compile chapters into a standard EPUB3 book."""
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    engine_dir = Path(__file__).resolve().parent
    epub_css = engine_dir / "templates" / "epub.css"

    tmp_dir = output_dir / "tmp_epub"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Merge chapters
    merged_md_parts: list[str] = []
    for ch_path in config.chapters:
        raw = ch_path.read_text(encoding="utf-8")
        cleaned = _clean_reader_markdown(raw)
        merged_md_parts.append(cleaned)
        merged_md_parts.append("\n\n---\n\n")

    merged_file = tmp_dir / f"{config.id}_epub_merged.md"
    merged_file.write_text("\n".join(merged_md_parts), encoding="utf-8")

    # 2. Output EPUB path
    epub_file = output_dir / f"{config.id}.epub"

    pandoc_cmd = [
        "pandoc",
        str(merged_file),
        "-o", str(epub_file),
        "--from", "gfm+raw_html",
        "--to", "epub3",
        "--css", str(epub_css),
        f"--metadata=title:{config.title}",
        f"--metadata=author:{config.author}",
        f"--metadata=publisher:{config.publisher}",
        f"--metadata=lang:{config.language}",
        f"--metadata=rights:{config.license}",
        f"--metadata=description:{config.summary or config.subtitle}",
        "--toc",
        "--toc-depth=2",
    ]

    if cover_png and cover_png.exists():
        pandoc_cmd.append(f"--epub-cover-image={cover_png.resolve()}")

    subprocess.run(pandoc_cmd, check=True)

    size_kb = epub_file.stat().st_size / 1024
    print(f"✓ EPUB generated: {epub_file} ({size_kb:.1f} KB)")
    return epub_file

"""Main CLI build entrypoint for the longform publishing engine."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

# Ensure project root is in sys.path
ROOT = Path(__file__).resolve().parent.parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from engine.config import BookConfig
from engine.cover_builder import build_cover
from engine.pdf_builder import build_pdf
from engine.epub_builder import build_epub
from engine.web_builder import build_web
from engine.catalog_builder import build_catalog


def build_single_book(book_dir: Path, output_base: Path, pdf: bool = True, epub: bool = True, cover: bool = True, web: bool = True) -> None:
    print(f"\n==========================================")
    print(f"📖 Building Book: {book_dir.name}")
    print(f"==========================================")

    config = BookConfig.load(book_dir)
    book_dist = output_base / config.id
    book_dist.mkdir(parents=True, exist_ok=True)

    cover_png = None
    if cover or pdf or epub:
        cover_png = build_cover(config, book_dist)

    if pdf:
        build_pdf(config, book_dist, cover_png)

    if epub:
        build_epub(config, book_dist, cover_png)

    if web:
        build_web(
            config,
            output_base,
            quark_url="https://pan.quark.cn/s/8defa2353e6f?pwd=WRan",
            baidu_url="https://pan.baidu.com/s/1DbZaBizoI5hpv1_8Kakmkw?pwd=fque",
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Longform Publishing Engine CLI")
    parser.add_argument("target", nargs="?", default=None, help="Target book path (e.g. books/living-alone-guide) or omit for all")
    parser.add_argument("--all", action="store_true", help="Build all outputs (cover, PDF, EPUB, catalog)")
    parser.add_argument("--pdf", action="store_true", help="Build PDF only")
    parser.add_argument("--epub", action="store_true", help="Build EPUB only")
    parser.add_argument("--cover", action="store_true", help="Build Cover only")
    parser.add_argument("--catalog", action="store_true", help="Build root README / Catalog only")
    parser.add_argument("--dist-dir", default="dist", help="Output directory (default: dist)")

    args = parser.parse_args()
    dist_dir = (ROOT / args.dist_dir).resolve()
    books_dir = (ROOT / "books").resolve()

    do_all = args.all or (not args.pdf and not args.epub and not args.cover and not args.catalog)
    do_pdf = args.pdf or do_all
    do_epub = args.epub or do_all
    do_cover = args.cover or do_all
    do_catalog = args.catalog or do_all

    if args.target:
        target_path = Path(args.target).resolve()
        if not target_path.exists():
            print(f"Error: Target path '{target_path}' does not exist.")
            return 1
        build_single_book(target_path, dist_dir, pdf=do_pdf, epub=do_epub, cover=do_cover)
    else:
        # Build all books in books/
        for sub in sorted(books_dir.iterdir()):
            if sub.is_dir() and (sub / "book.yaml").exists():
                build_single_book(sub, dist_dir, pdf=do_pdf, epub=do_epub, cover=do_cover)

    if do_catalog:
        build_catalog(books_dir, ROOT)

    print("\n✨ All tasks completed successfully!")
    return 0


if __name__ == "__main__":
    sys.exit(main())

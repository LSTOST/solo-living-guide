"""PDF builder using Pandoc + WeasyPrint + PyPDF."""
from __future__ import annotations

import html
import re
import subprocess
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

from engine.config import BookConfig


def _clean_reader_markdown(text: str) -> str:
    """Clean internal bookkeeping and ensure clean reader-facing text."""
    replacements = [
        (
            r"本章住房合同和退租边界依据见 \[P0 来源账本\]\([^)]*\)。",
            "执行前请以当地法规、合同文本、物业或专业人士意见为准。",
        ),
        (
            r"本章高风险动作依据见 \[P0 来源账本\]\([^)]*\)。",
            "遇到具体风险时，请以当地消防、警方、医疗机构或物业的正式指引为准。",
        ),
        (
            r"本章维修责任和争议边界依据见 \[P0 来源账本\]\([^)]*\)。",
            "维修责任和争议处理请以合同、当地法规和专业意见为准。",
        ),
        (
            r"本章心理援助和应急处置边界依据见 \[P0 来源账本\]\([^)]*\)。",
            "遇到心理危机或紧急情况，请联系当地正规机构、急救服务或可信联系人。",
        ),
        (
            r"本章个人信息、自动扣款和反诈边界依据见 \[P0 来源账本\]\([^)]*\)。",
            "涉及个人信息、自动扣款和反诈时，请通过服务方、银行或平台的官方渠道核验。",
        ),
        (
            r"本章医疗、医保和个人信息边界依据见 \[P0 来源账本\]\([^)]*\)。",
            "本章涉及医疗、医保和个人信息的判断，请以当地正规机构、医保经办渠道和专业人员意见为准。",
        ),
        (
            r"医疗和人身安全不能等“存够备用金”才处理；出现急危重症按第 11 章和来源账本处理。",
            "医疗和人身安全不能等“存够备用金”才处理；出现急危重症按第 11 章和当地正规机构的指引处理。",
        ),
        (
            r"涉及合同、押金、续租、提前退租和维修责任时，先查看本手册“(?:来源与核验说明|参考资料)”，再以所在地规则、实际合同和证据为准。",
            "",
        ),
    ]
    for pat, rep in replacements:
        text = re.sub(pat, rep, text)

    # Tool names cleanup
    text = re.sub(r"（v1\.\d+.*?active）", "", text)
    text = re.sub(r"\s*v1\.\d+.*?active", "", text)
    text = text.replace("来源账本", "参考资料与使用边界")
    text = text.replace("来源台账", "主要参考资料")
    return text


def _process_chapter_markdown(md_path: Path, assets_dir: Path | None) -> str:
    raw = md_path.read_text(encoding="utf-8")
    cleaned = _clean_reader_markdown(raw)

    # Check if this chapter has an illustration
    ch_num_match = re.search(r"第(\d{2})章", md_path.name)
    if ch_num_match and assets_dir:
        ch_num = ch_num_match.group(1)
        illus_dir = assets_dir / "illustrations"
        if illus_dir.exists():
            matches = sorted(illus_dir.glob(f"第{ch_num}章_*.png"))
            if matches:
                img_path = matches[0].resolve()
                # Check for fenced code intro block under H1
                intro_match = re.search(r"(?ms)^(#\s+第\s*\d{2}\s*章[^\n]*)\n\s*```\n(.*?)\n```", cleaned)
                if intro_match:
                    h1 = intro_match.group(1)
                    intro_body = intro_match.group(2).strip()
                    lines = [f"<p>{html.escape(l.strip())}</p>" for l in intro_body.splitlines() if l.strip()]
                    intro_html = (
                        f"{h1}\n\n"
                        f'<div class="chapter-opening">\n'
                        f'  <img src="{img_path.as_uri()}" class="chapter-illustration" alt="章节配图" />\n'
                        f'  <div class="chapter-intro-text">\n'
                        f'    {"".join(lines)}\n'
                        f'  </div>\n'
                        f'</div>\n'
                    )
                    cleaned = cleaned[:intro_match.start()] + intro_html + cleaned[intro_match.end():]

    return cleaned


def build_pdf(config: BookConfig, output_dir: Path, cover_png: Path | None = None) -> Path:
    """Compile chapters into a unified PDF."""
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)
    engine_dir = Path(__file__).resolve().parent
    templates_dir = engine_dir / "templates"
    fonts_dir = (engine_dir / "fonts").resolve()

    tmp_dir = output_dir / "tmp_pdf"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Merge Markdown chapters
    merged_md_parts: list[str] = []
    for ch_path in config.chapters:
        ch_text = _process_chapter_markdown(ch_path, config.assets_dir)
        merged_md_parts.append(ch_text)
        merged_md_parts.append("\n\n---\n\n")

    full_md = "\n".join(merged_md_parts)
    merged_md_file = tmp_dir / f"{config.id}_merged.md"
    merged_md_file.write_text(full_md, encoding="utf-8")

    # 2. Run Pandoc to generate HTML body fragment
    html_body_file = tmp_dir / f"{config.id}_body.html"
    pandoc_cmd = [
        "pandoc",
        str(merged_md_file),
        "--from", "gfm+raw_html",
        "--to", "html5",
        "--output", str(html_body_file),
    ]
    subprocess.run(pandoc_cmd, check=True)
    body_content = html_body_file.read_text(encoding="utf-8")

    # 3. Inject into manual.html
    html_template = (templates_dir / "manual.html").read_text(encoding="utf-8")
    css_template = (templates_dir / "manual.css").read_text(encoding="utf-8")

    rendered_css = css_template.replace("{{ fonts_dir }}", fonts_dir.as_uri()) \
                               .replace("{{ paper }}", config.design.paper_color) \
                               .replace("{{ ink }}", config.design.ink_color) \
                               .replace("{{ deep }}", config.design.deep_color) \
                               .replace("{{ muted }}", config.design.muted_color) \
                               .replace("{{ line }}", config.design.line_color) \
                               .replace("{{ accent }}", config.design.accent_color) \
                               .replace("{{ title }}", config.title) \
                               .replace("{{ author }}", config.author) \
                               .replace("{{ license }}", config.license)

    cover_section = ""
    if cover_png and cover_png.exists():
        cover_section = f'<div class="cover-page"><img src="{cover_png.resolve().as_uri()}" class="cover-img" alt="Cover" /></div>\n'

    full_html = html_template.replace("{{ title }}", html.escape(config.title)) \
                             .replace("{{ base }}", config.book_dir.resolve().as_uri() + "/") \
                             .replace("{{ css }}", rendered_css) \
                             .replace("{{ content }}", cover_section + body_content)

    full_html_file = tmp_dir / f"{config.id}_final.html"
    full_html_file.write_text(full_html, encoding="utf-8")

    # 4. Compile with WeasyPrint
    raw_pdf_file = tmp_dir / f"{config.id}_raw.pdf"
    weasy_cmd = [
        "weasyprint",
        str(full_html_file),
        str(raw_pdf_file),
    ]
    subprocess.run(weasy_cmd, check=True)

    # 5. Metadata and final output with pypdf
    final_pdf_path = output_dir / f"{config.id}.pdf"
    reader = PdfReader(str(raw_pdf_file))
    writer = PdfWriter()
    writer.append(reader)

    writer.add_metadata({
        "/Title": config.title,
        "/Author": config.author,
        "/Subject": config.subtitle or config.title,
        "/Creator": "SentioLab Longform Publishing Engine",
        "/Producer": "Pandoc + WeasyPrint + PyPDF",
    })

    with final_pdf_path.open("wb") as f:
        writer.write(f)

    print(f"✓ PDF generated: {final_pdf_path} ({len(reader.pages)} pages)")
    return final_pdf_path

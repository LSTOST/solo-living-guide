"""Generates high-aesthetic SVG/PNG/PDF covers based on BookConfig and design tokens."""
from __future__ import annotations

import html
import subprocess
from pathlib import Path
from engine.config import BookConfig


COVER_HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<style>
@font-face {{
  font-family: "NotoSerifSC";
  src: url("{fonts_dir}/NotoSerifSC-Regular-static.ttf") format("truetype");
  font-weight: normal;
}}
@font-face {{
  font-family: "NotoSansSC";
  src: url("{fonts_dir}/NotoSansSC-Bold-static.ttf") format("truetype");
  font-weight: bold;
}}
@font-face {{
  font-family: "NotoSansSCRegular";
  src: url("{fonts_dir}/NotoSansSC-VF.ttf") format("truetype");
  font-weight: normal;
}}

@page {{
  size: 595pt 842pt; /* A4 */
  margin: 0;
  background: {paper};
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

body {{
  width: 595pt;
  height: 842pt;
  background-color: {paper};
  color: {ink};
  font-family: "NotoSerifSC", serif;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  padding: 48pt 44pt;
  position: relative;
  overflow: hidden;
}}

.outer-border {{
  position: absolute;
  top: 24pt;
  left: 24pt;
  right: 24pt;
  bottom: 24pt;
  border: 1pt solid {line};
  pointer-events: none;
}}

.inner-border {{
  position: absolute;
  top: 28pt;
  left: 28pt;
  right: 28pt;
  bottom: 28pt;
  border: 0.5pt dashed {line};
  pointer-events: none;
}}

.header {{
  display: flex;
  justify-content: space-between;
  align-items: center;
  border-bottom: 1.5pt solid {ink};
  padding-bottom: 14pt;
}}

.header-badge {{
  font-family: "NotoSansSC", sans-serif;
  font-size: 9pt;
  font-weight: bold;
  letter-spacing: 2pt;
  color: {deep};
  display: flex;
  align-items: center;
}}

.header-badge::before {{
  content: "";
  display: inline-block;
  width: 8pt;
  height: 8pt;
  background-color: {accent};
  border-radius: 2pt;
  margin-right: 6pt;
}}

.header-version {{
  font-family: "NotoSansSCRegular", sans-serif;
  font-size: 8.5pt;
  color: {muted};
  letter-spacing: 1pt;
}}

.main-content {{
  display: flex;
  flex-direction: column;
  justify-content: center;
  padding: 30pt 12pt;
}}

.series-tag {{
  font-family: "NotoSansSC", sans-serif;
  font-size: 11pt;
  font-weight: bold;
  color: {accent};
  letter-spacing: 3pt;
  text-transform: uppercase;
  margin-bottom: 16pt;
}}

.title {{
  font-family: "NotoSerifSC", serif;
  font-size: 38pt;
  line-height: 1.25;
  color: {ink};
  font-weight: normal;
  letter-spacing: 1.5pt;
  margin-bottom: 16pt;
}}

.divider-line {{
  width: 60pt;
  height: 3pt;
  background-color: {accent};
  margin-bottom: 20pt;
}}

.subtitle {{
  font-family: "NotoSansSCRegular", sans-serif;
  font-size: 14pt;
  line-height: 1.6;
  color: {muted};
  max-width: 420pt;
  margin-bottom: 28pt;
}}

.summary-card {{
  background: rgba(220, 229, 214, 0.35);
  border-left: 3pt solid {deep};
  padding: 14pt 18pt;
  border-radius: 0 4pt 4pt 0;
}}

.summary-text {{
  font-family: "NotoSansSCRegular", sans-serif;
  font-size: 9.5pt;
  line-height: 1.7;
  color: {ink};
}}

.footer {{
  border-top: 1pt solid {line};
  padding-top: 14pt;
  display: flex;
  justify-content: space-between;
  align-items: flex-end;
}}

.footer-left {{
  display: flex;
  flex-direction: column;
  gap: 4pt;
}}

.author {{
  font-family: "NotoSansSC", sans-serif;
  font-size: 9.5pt;
  font-weight: bold;
  color: {deep};
}}

.license {{
  font-family: "NotoSansSCRegular", sans-serif;
  font-size: 8pt;
  color: {muted};
}}

.footer-right {{
  text-align: right;
  font-family: "NotoSansSCRegular", sans-serif;
  font-size: 8pt;
  color: {muted};
}}
</style>
</head>
<body>
  <div class="outer-border"></div>
  <div class="inner-border"></div>

  <div class="header">
    <div class="header-badge">{publisher} · 独居生活工具</div>
    <div class="header-version">VERSION {version} · {date}</div>
  </div>

  <div class="main-content">
    <div class="series-tag">LONGFORM PUBLISHING SERIES</div>
    <h1 class="title">{title}</h1>
    <div class="divider-line"></div>
    <div class="subtitle">{subtitle}</div>
    {summary_html}
  </div>

  <div class="footer">
    <div class="footer-left">
      <div class="author">{author}</div>
      <div class="license">许可协议：{license}</div>
    </div>
    <div class="footer-right">
      <div>开源长文出版引擎自动化构建</div>
      <div>SentioLab Open Source Publishing Engine</div>
    </div>
  </div>
</body>
</html>
"""


def build_cover(config: BookConfig, output_dir: Path) -> Path:
    """Build or copy cover image for the book."""
    output_dir.mkdir(parents=True, exist_ok=True)
    cover_png = output_dir / f"{config.id}_cover.png"

    # If book provides custom/official cover image, use it directly
    if config.cover_image and config.cover_image.exists():
        import shutil
        shutil.copy(config.cover_image, cover_png)
        print(f"✓ Official cover copied: {cover_png}")
        return cover_png

    engine_dir = Path(__file__).resolve().parent
    fonts_dir = engine_dir / "fonts"

    summary_html = ""
    if config.summary:
        summary_html = f"""<div class="summary-card">
      <div class="summary-text">{html.escape(config.summary)}</div>
    </div>"""

    rendered_html = COVER_HTML_TEMPLATE.format(
        fonts_dir=fonts_dir.as_uri(),
        paper=config.design.paper_color,
        ink=config.design.ink_color,
        deep=config.design.deep_color,
        muted=config.design.muted_color,
        line=config.design.line_color,
        accent=config.design.accent_color,
        title=html.escape(config.title),
        subtitle=html.escape(config.subtitle),
        version=html.escape(config.version),
        author=html.escape(config.author),
        publisher=html.escape(config.publisher),
        license=html.escape(config.license),
        date=html.escape(config.date),
        summary_html=summary_html,
    )

    html_path = output_dir / f"{config.id}_cover.html"
    html_path.write_text(rendered_html, encoding="utf-8")

    cover_pdf = output_dir / f"{config.id}_cover.pdf"
    cover_png = output_dir / f"{config.id}_cover.png"

    # Use weasyprint to generate cover PDF
    cmd = [
        "weasyprint",
        str(html_path),
        str(cover_pdf),
    ]
    subprocess.run(cmd, check=True)

    # Convert 1st page of cover PDF to PNG
    cmd_png = [
        "pdftoppm",
        "-png",
        "-r", "150",
        "-singlefile",
        str(cover_pdf),
        str(output_dir / f"{config.id}_cover"),
    ]
    subprocess.run(cmd_png, check=True)

    print(f"✓ Cover generated: {cover_png}")
    return cover_png

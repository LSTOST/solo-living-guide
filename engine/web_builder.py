"""Standalone Web Reader builder for GitHub Pages / web reading."""
from __future__ import annotations

import html
import subprocess
from pathlib import Path
from engine.config import BookConfig
from engine.pdf_builder import _process_chapter_markdown


WEB_TEMPLATE = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title} · 在线阅读版</title>
<style>
:root {{
  --bg: #F7F2E8;
  --text: #20352A;
  --sidebar-bg: #EFE9DC;
  --sidebar-border: #D8D0C2;
  --accent: #F37021;
  --card-bg: rgba(220, 229, 214, 0.4);
  --line: #B9C7B6;
  --deep: #143D2B;
}}

* {{
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}}

body {{
  font-family: -apple-system, BlinkMacSystemFont, "PingFang SC", "Hiragino Sans GB", "Microsoft YaHei", "Noto Serif SC", serif;
  background-color: var(--bg);
  color: var(--text);
  line-height: 1.8;
  display: flex;
  min-height: 100vh;
}}

/* Top Navigation Bar */
.top-nav {{
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 56px;
  background: var(--bg);
  border-bottom: 1px solid var(--sidebar-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 20px;
  z-index: 100;
  backdrop-filter: blur(8px);
}}

.nav-brand {{
  font-weight: bold;
  font-size: 16px;
  color: var(--deep);
  display: flex;
  align-items: center;
  gap: 8px;
}}

.nav-links {{
  display: flex;
  gap: 12px;
}}

.nav-btn {{
  text-decoration: none;
  font-size: 13px;
  padding: 6px 14px;
  border-radius: 20px;
  font-weight: 500;
  transition: all 0.2s;
}}

.nav-btn-primary {{
  background: var(--accent);
  color: white;
}}

.nav-btn-secondary {{
  background: var(--sidebar-bg);
  color: var(--deep);
  border: 1px solid var(--sidebar-border);
}}

/* Sidebar */
.sidebar {{
  width: 280px;
  position: fixed;
  top: 56px;
  bottom: 0;
  left: 0;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  overflow-y: auto;
  padding: 24px 16px;
}}

.sidebar h3 {{
  font-size: 12px;
  text-transform: uppercase;
  letter-spacing: 1.5px;
  color: #7A756F;
  margin-bottom: 12px;
  padding-left: 8px;
}}

.sidebar ul {{
  list-style: none;
}}

.sidebar li a {{
  display: block;
  padding: 8px 12px;
  color: var(--text);
  text-decoration: none;
  font-size: 14px;
  border-radius: 6px;
  transition: all 0.15s;
}}

.sidebar li a:hover {{
  background: rgba(0, 0, 0, 0.05);
  color: var(--accent);
}}

/* Main Content Area */
.content-wrapper {{
  margin-left: 280px;
  margin-top: 56px;
  flex: 1;
  padding: 40px 60px 80px;
  max-width: 960px;
}}

.content {{
  background: var(--bg);
}}

h1 {{
  font-size: 28px;
  color: var(--deep);
  margin: 40px 0 16px;
  padding-bottom: 8px;
  border-bottom: 2px solid var(--accent);
}}

h2 {{
  font-size: 20px;
  color: var(--deep);
  margin: 28px 0 12px;
}}

h3 {{
  font-size: 16px;
  margin: 20px 0 8px;
}}

p {{
  margin-bottom: 14px;
  text-align: justify;
}}

ul, ol {{
  margin: 0 0 16px 24px;
}}

li {{
  margin-bottom: 6px;
}}

blockquote {{
  margin: 18px 0;
  padding: 12px 18px;
  background: var(--card-bg);
  border-left: 4px solid var(--deep);
  border-radius: 0 6px 6px 0;
}}

table {{
  width: 100%;
  border-collapse: collapse;
  margin: 20px 0;
  font-size: 14px;
}}

th, td {{
  border: 1px solid var(--sidebar-border);
  padding: 8px 12px;
  text-align: left;
}}

th {{
  background: rgba(220, 229, 214, 0.7);
  color: var(--deep);
}}

img {{
  max-width: 100%;
  height: auto;
  border-radius: 6px;
  margin: 20px auto;
  display: block;
}}

hr {{
  border: none;
  border-top: 1px dashed var(--line);
  margin: 36px 0;
}}

@media (max-width: 768px) {{
  .sidebar {{
    display: none;
  }}
  .content-wrapper {{
    margin-left: 0;
    padding: 20px 18px 60px;
  }}
}}
</style>
</head>
<body>

<header class="top-nav">
  <div class="nav-brand">📖 {title}</div>
  <div class="nav-links">
    <a href="{quark_url}" target="_blank" class="nav-btn nav-btn-primary">⚡ 夸克网盘下载</a>
    <a href="{baidu_url}" target="_blank" class="nav-btn nav-btn-secondary">☁️ 百度网盘下载</a>
  </div>
</header>

<aside class="sidebar">
  <h3>全书目录导航</h3>
  <ul>
    {sidebar_links}
  </ul>
</aside>

<main class="content-wrapper">
  <article class="content">
    {body_content}
  </article>
</main>

</body>
</html>
"""


def build_web(config: BookConfig, output_dir: Path, quark_url: str = "", baidu_url: str = "") -> Path:
    """Compile chapters into a single-page responsive web reader."""
    output_dir = output_dir.resolve()
    output_dir.mkdir(parents=True, exist_ok=True)

    tmp_dir = output_dir / "tmp_web"
    tmp_dir.mkdir(parents=True, exist_ok=True)

    # 1. Merge chapters and build TOC links
    merged_md_parts: list[str] = []
    sidebar_links: list[str] = []

    for ch_path in config.chapters:
        ch_text = _process_chapter_markdown(ch_path, config.assets_dir)
        ch_name = ch_path.stem.replace("_", " ")
        # Add anchor to H1
        ch_id = f"ch-{ch_path.stem}"
        sidebar_links.append(f'<li><a href="#{ch_id}">{html.escape(ch_name)}</a></li>')
        
        # Inject anchor in MD
        ch_text = f'<div id="{ch_id}"></div>\n\n' + ch_text
        merged_md_parts.append(ch_text)
        merged_md_parts.append("\n\n---\n\n")

    merged_file = tmp_dir / f"{config.id}_web_merged.md"
    merged_file.write_text("\n".join(merged_md_parts), encoding="utf-8")

    # 2. Run Pandoc
    body_html_file = tmp_dir / f"{config.id}_web_body.html"
    pandoc_cmd = [
        "pandoc",
        str(merged_file),
        "--from", "gfm+raw_html",
        "--to", "html5",
        "--output", str(body_html_file),
    ]
    subprocess.run(pandoc_cmd, check=True)
    body_html = body_html_file.read_text(encoding="utf-8")

    # 3. Inject into full reader template
    final_html = WEB_TEMPLATE.format(
        title=html.escape(config.title),
        quark_url=quark_url,
        baidu_url=baidu_url,
        sidebar_links="\n    ".join(sidebar_links),
        body_content=body_html,
    )

    out_file = output_dir / "index.html"
    out_file.write_text(final_html, encoding="utf-8")
    print(f"✓ Web Reader generated: {out_file}")
    return out_file

# 🛠️ Longform Publishing Engine · 开发者与贡献指南

本项目采用 **Book-as-Code** 架构，将手册内容（Markdown）与排版引擎解耦。作者只需维护一份干净的 Markdown 和 `book.yaml`，系统通过 CI/CD 自动编译生成出版级 **PDF**、**EPUB**、**网页版**、**封面** 与 **GitHub Release**。

---

## 🏗️ 架构概览

```text
books/
└── [book-slug]/
    ├── book.yaml        # 元数据、主题色、章节编排
    ├── content/         # 正文 Markdown (00_导读.md, 01_xxx.md...)
    └── assets/          # 章节插画、图表与矢量资源
engine/
├── config.py            # book.yaml 解析器
├── cover_builder.py     # 封面渲染器 (Pillow / WeasyPrint)
├── pdf_builder.py       # WeasyPrint 出版级排版引擎
├── epub_builder.py      # Pandoc EPUB3 编译器
├── catalog_builder.py   # README / Catalog 自动生成器
└── build.py             # CLI 命令行统一入口
```

### 自动化发布流水线：

```mermaid
flowchart LR
    A["✍️ 编写 Markdown<br/>+ book.yaml"] -->|git push| B["⚙️ GitHub Actions CI"]
    B --> C["🎨 渲染标准极简封面 (PNG/SVG)"]
    B --> D["📄 编译 WeasyPrint 排版 PDF (A4/B5)"]
    B --> E["📱 编译 Pandoc EPUB3 电子书"]
    B --> F["🌐 部署 GitHub Pages 在线阅读站"]
    C & D & E --> G["📦 自动创建 GitHub Release"]
```

---

## 💻 本地构建与写作

### 1. 环境依赖

- Python 3.10+
- Pandoc 3.0+
- WeasyPrint 60.0+
- Poppler (`pdfinfo`, `pdftoppm`)

```bash
# macOS
brew install pandoc pango weasyprint poppler
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 2. 命令行使用

```bash
# 编译所有手册（PDF、EPUB、封面与 README）
python engine/build.py --all

# 仅编译指定单本手册
python engine/build.py books/living-alone-guide --all

# 单独编译 PDF / EPUB / 封面
python engine/build.py books/living-alone-guide --pdf
python engine/build.py books/living-alone-guide --epub
python engine/build.py books/living-alone-guide --cover

# 仅刷新根目录 README 矩阵
python engine/build.py --catalog
```

---

## 📝 如何新增一本小书？

1. 在 `books/` 目录下新建一个文件夹，如 `books/my-new-guide/`。
2. 创建 `book.yaml` 并声明元数据：
   ```yaml
   id: "my-new-guide"
   title: "独居饮食规划手册"
   subtitle: "一人食的备餐逻辑与营养平衡"
   version: "1.0.0"
   author: "知我实验室 / SentioLab"
   license: "CC BY-NC-SA 4.0"
   date: "2026-08"
   chapters:
     - "content/00_intro.md"
     - "content/01_meal_prep.md"
   ```
3. 在 `content/` 目录下编写 Markdown 章节。
4. 提交代码并推送到 main 分支：
   ```bash
   git add books/my-new-guide
   git commit -m "feat: 新增《独居饮食规划手册》"
   git push origin main
   ```
   **GitHub Actions CI 将自动完成封面排版、PDF/EPUB 构建与 Release 挂载！**

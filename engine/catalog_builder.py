"""Generates reader-facing README.md for the book repository."""
from __future__ import annotations

from pathlib import Path
from engine.config import BookConfig


READER_README_TEMPLATE = """# 《独居生活指南》 🏠

> **一个人住，先把生活底线搭起来。**  
> 独居不要求你永远不出问题，而是出问题时知道先做什么、何时停止自行处理、向谁求助。  
> 本手册将复杂的独居生活拆解为 **可以判断、可以执行、可以回查** 的标准化生活工具。

[![License: CC BY-NC-SA 4.0](https://img.shields.io/badge/License-CC%20BY--NC--SA%204.0-orange.svg)](https://creativecommons.org/licenses/by-nc-sa/4.0/)
[![Version](https://img.shields.io/badge/Version-v1.2.0-blue.svg)](#-版本与更新)
[![Pages](https://img.shields.io/badge/PDF%20Pages-131P-brightgreen.svg)](https://pan.quark.cn/s/8defa2353e6f?pwd=WRan)
[![Build Status](https://github.com/{github_repo}/actions/workflows/publish.yml/badge.svg)](https://github.com/{github_repo}/actions/workflows/publish.yml)

---

<p align="center">
  <img src="dist/living-alone-guide/living-alone-guide_cover.png" width="440" alt="《独居生活指南》官方封面" style="box-shadow: 0 4px 18px rgba(0,0,0,0.12); border-radius: 8px;">
</p>

## 📥 免费获取与在线阅读

本手册为完全开放的公益数字小书，提供 **网页在线阅读** 与 **网盘全量打包下载（PDF + EPUB）**：

| 获取通道 | 包含格式与特性 | 访问 / 下载直达 |
| :--- | :--- | :--- |
| 🌐 **网页在线阅读版** | 即开即读 · 手机/平板/电脑自适应 · 目录导航 | 👉 **[点击立即在线阅读](https://lstost.github.io/solo-living-guide/)** |
| ⚡ **夸克网盘极速下载** | 131页高清出版级 PDF（带大纲插画）+ EPUB 电子书 | 👉 **[前往夸克网盘下载](https://pan.quark.cn/s/8defa2353e6f?pwd=WRan)** *(提取码: `WRan`)* |
| ☁️ **百度网盘备用下载** | 131页高清出版级 PDF（带大纲插画）+ EPUB 电子书 | 👉 **[前往百度网盘下载](https://pan.baidu.com/s/1DbZaBizoI5hpv1_8Kakmkw?pwd=fque)** *(提取码: `fque`)* |

> 💡 **格式建议**：
> - **PDF 格式（131页）**：包含完整手绘封面、11幅章节插画、版式排版与结构化书签，最适合在电脑、iPad 或打印阅读。
> - **EPUB 格式**：流式自适应排版，最适合导入手机、微信读书、Apple Books 或 Kindle 阅读。

---

## 🎯 核心理念：先保底，再执行

遇到任何独居生活问题，手册遵循 **五步保底原则**：

1. **先确认场景和边界**：现在发生了什么，是否涉及人身安全、急救、合同违约或高风险账户损失。
2. **先处理不能拖的事**：先保人身安全，再保住址、合同、账户、证据和基本生活秩序。
3. **把问题拆成下一步**：只做当前能验证、能记录、能完成的动作，不需一口气解决全部问题。
4. **条件不满足立即停止并求助**：环境不安全、无法确认责任、症状加重或对方威胁时，停止自行处理，立即向正规专业机构求助。
5. **留下记录并更新工具**：记录时间、地点、对象、承诺与证据，让下次处理同类问题不用重新猜。

---

## 📖 全书 11 章核心知识矩阵

全书包含完整 11 个章节，覆盖搬出前到长期独居的全生命周期：

| 章节 | 核心主题 | 解决的关键问题 |
| :--- | :--- | :--- |
| **第 01 章** | **独居前准备** | 独居适配自测、首次独居启动预算估算、个人能力缺口排查、搬出前准备清单 |
| **第 02 章** | **找房看房** | 看房前筛选漏斗、现场避坑检查清单、房源多维度打分对比、5类高风险房型规避 |
| **第 03 章** | **签约搬家** | 租赁合同关键条款排查、交接验房留证、搬家打包顺序与第一晚入住检查清单 |
| **第 04 章** | **居家安全** | 门窗安全加固、独居应急包配置、紧急联络人约定、火灾/燃气/触电/疑似入侵应急预案 |
| **第 05 章** | **预算采购** | 独居月度固定支出规划、首次采购清单、首日必买清单、缓买原则与备用金分层 |
| **第 06 章** | **一人食系统** | 极简厨房基础配置、一周科学备菜法、冰箱分区管理、外卖与自做饭的精力平衡 |
| **第 07 章** | **收纳清洁** | 小户型分区收纳动线、每周家务节奏表、厨卫顽固污渍处理、物品断舍离原则 |
| **第 08 章** | **维修沟通** | 房屋报修标准流程、维修责任边界划分、房东拖延沟通话术、邻里噪音沟通模板 |
| **第 09 章** | **生活秩序** | 最低生活秩序兜底清单、一周生活节奏管理、独居突发情绪急救、周末充电安排 |
| **第 10 章** | **长期独居** | 重要事务年检清单、独居一年复盘反思、固定支出优化、敏感个人信息分层保护 |
| **第 11 章** | **健康就医** | 独居就医流程准备、跨省异地医保备案与结算、家庭常备药品清单、夜间急诊应对 |

---

## 🧭 三种阅读路径

- 🔰 **通读（第一次独居）**：按第 01 章到第 11 章阅读。先建立住房、预算和安全底线，再补日常运转、长期管理和健康就医。
- ⚡ **跳读（按具体问题查阅）**：遇到具体问题时直接翻到对应章节（找房看第 02 章、签约退租看第 03 章、消防燃气外伤看第 04 章、房屋报修看第 08 章、生病就医看第 11 章）。
- 📋 **行动（提取清单工具）**：直接打开各章配套的表格工具，用于打印、手写或在平板中勾选记录。

---

## ⚖️ 权威依据与使用边界

- **编制依据**：本手册正文依据国家卫健委《健康素养核心释义》、国家消防救援局官方指引、国务院《住房租赁条例》、市场监管总局《城镇房屋租赁合同示范文本》、民法典等权威法规与规范编制。
- **安全边界声明**：本手册不替代医生、药师、律师、警方、消防、燃气抢修、物业或其他专业机构的现场判断。涉及人身安全、急危重症、火灾、燃气泄漏、触电、明确威胁、合同争议或心理危机时，请先离开危险并联系当地正规官方渠道。

---

## 📄 版权与许可

- **手册内容**：采用 **[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.zh)**（知识共享 署名-非商业性使用-相同方式共享 4.0 国际许可协议）。任何人均可免费下载、阅读、打印和分享，但不得用于商业售卖。
- **出品方**：**知我实验室 / SentioLab**

---

<p align="center">
  <sub>💡 <b>开发者 / 出版引擎</b>：本项目基于 <b>Book-as-Code</b> 自动化出版系统构建，技术架构与本地编译指南请查阅 <a href="CONTRIBUTING.md">CONTRIBUTING.md</a>。</sub>
</p>
"""


def build_catalog(books_dir: Path, root_dir: Path, github_repo: str = "LSTOST/solo-living-guide") -> Path:
    """Generate reader-first root README.md."""
    books_dir = books_dir.resolve()
    root_dir = root_dir.resolve()

    readme_text = READER_README_TEMPLATE.format(
        github_repo=github_repo,
    )

    output_readme = root_dir / "README.md"
    output_readme.write_text(readme_text, encoding="utf-8")
    print(f"✓ Reader-facing README generated: {output_readme}")
    return output_readme

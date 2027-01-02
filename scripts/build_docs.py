# -*- coding: utf-8 -*-
"""
scripts/build_docs.py
Compile posts/*.md into articles/*.html and regenerate sitemap.xml / feed.xml.

The site is published at the custom-domain root https://polohu.page/ and can also
be previewed locally with `python -m http.server`. All generated asset paths are
relative so both environments work without a /khalil-blog/ prefix.
"""

from __future__ import annotations

import html
import json
import os
import re
from datetime import datetime, timezone
from email.utils import format_datetime
from pathlib import Path

WORKSPACE_DIR = Path(__file__).resolve().parent.parent
POSTS_DIR = WORKSPACE_DIR / "posts"
ARTICLES_DIR = WORKSPACE_DIR / "articles"
SITE_URL = "https://polohu.page"
SITE_NAME = "Khalil — Digital Systems & Engineering Monograph"
SITE_DESCRIPTION = (
    "Khalil 的个人工程典籍与硬件手记，记录数字逻辑设计、FPGA 实战、DSP 与底层体系结构推演。"
)
ASSET_VERSION = "20270102b"

ARTICLES = [
    {
        "slug": "fpga-zynq-fir-filter",
        "source": "fpga-zynq-fir-filter.md",
        "title": "基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现",
        "page_title": "Zynq-7000 动态任意 FIR 滤波器设计与实现 | Khalil 硬件工程手记",
        "og_title": "Zynq-7000 动态任意 FIR 滤波器设计与实现 | Khalil",
        "description": "基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现，涵盖 50 MSPS 实时采样、400 阶偶对称滤波与软硬件协同设计。",
        "nav_label": "Zynq-7000 动态 FIR 滤波器",
        "nav_icon": "🔬",
        "nav_badge": "NEW",
        "nav_badge_class": "",
        "meta_tags": ["FOLIO 2026.10", "HARDWARE MONOGRAPH", "XC7Z020 + ADA107"],
        "abstract": "本篇工程典籍详尽记录从 PC 端 Python 窗口法算法建模、自适应 0 dB 增益峰值校正，到 ARM PS 端四段式单拍握手、FPGA PL 端 FIR Compiler 7.2 400 阶硬件流水线及双相时钟架构的完整实战闭环。",
        "callout_title": "工程背景与情况说明",
        "callout_body": "本项目已完成全链路硬件验证（Z7-Lite 开发板 + ADA107 高速子卡 + 示波器）。系统支持低通、高通、带通、带阻等任意类型滤波器的毫秒级动态在线重载，通带峰值增益严格稳定在 1.0 (0 dB)，无削顶失真，无额外衰减。",
        "date": "2026-10-01",
        "read_minutes": 25,
    },
    {
        "slug": "fpga-lcd-sd-card-image-display",
        "source": "fpga-lcd-sd-card-image-display.md",
        "title": "FPGA 实现 LCD 显示 SD 卡内的图片（基于 GOWIN）",
        "page_title": "FPGA 实现 LCD 显示 SD 卡内的图片 | Khalil 硬件工程手记",
        "og_title": "FPGA 实现 LCD 显示 SD 卡内的图片（基于 GOWIN） | Khalil",
        "description": "基于高云 GOWIN FPGA 的 24-bit RGB 消隐区同步时序推导、SDIO 物理层状态机与 SD 卡图片显示实现记录。",
        "nav_label": "GOWIN LCD 显示 SD 卡图片",
        "nav_icon": "⚡",
        "nav_badge": "全文",
        "nav_badge_class": " badge-outline",
        "meta_tags": ["FOLIO 2026.09.04", "COURSE PROJECT / FPGA", "22 MIN READ"],
        "abstract": "基于 GOWIN 平台，从 RGB 显示时序、消隐区参数计算到 SDIO 物理层状态机设计，记录图片显示链路的设计与软硬件实现细节。",
        "callout_title": "工程实战说明",
        "callout_body": "本项目已在高云 GW1NR-9C 硬件平台通过逻辑分析仪与示波器验证，实现了 480×272 分辨率下的 24-bit 纯硬件零帧延迟流水线读取与显示。",
        "date": "2026-09-04",
        "read_minutes": 22,
    },
]


def slugify_heading(text: str, fallback: str) -> str:
    cleaned = re.sub(r"<[^>]+>", "", text)
    cleaned = re.sub(r"[`*_\[\]()]", "", cleaned)
    cleaned = re.sub(r"\s+", "-", cleaned.strip().lower())
    cleaned = re.sub(r"[^0-9a-z\u4e00-\u9fff\-]+", "", cleaned)
    return cleaned or fallback


def inline_format(text: str) -> str:
    placeholders: list[str] = []

    def stash(fragment: str) -> str:
        placeholders.append(fragment)
        return f"@@PH{len(placeholders) - 1}@@"

    def stash_code(match: re.Match[str]) -> str:
        return stash(f"<code>{html.escape(match.group(1))}</code>")

    text = re.sub(r"`([^`]+)`", stash_code, text)
    text = html.escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    text = re.sub(r"(?<![\w*])\*(?!\s)([^*]+?)(?<!\s)\*(?![\w*])", r"<em>\1</em>", text)
    text = re.sub(
        r"\[([^\]]+)\]\(([^)]+)\)",
        lambda m: f'<a href="{html.escape(m.group(2), quote=True)}">{m.group(1)}</a>',
        text,
    )
    for idx, fragment in enumerate(placeholders):
        text = text.replace(f"@@PH{idx}@@", fragment)
    return text


def localize_image_src(src: str) -> str:
    if "typora-user-images" in src:
        filename = src.replace("\\", "/").rsplit("/", 1)[-1]
        return f"../assets/images/zynq-fir/{filename}"
    return src


def parse_markdown(md_text: str) -> tuple[str, list[dict]]:
    lines = md_text.splitlines()
    html_out: list[str] = []
    toc_items: list[dict] = []

    in_code_block = False
    code_lang = ""
    code_lines: list[str] = []

    in_table = False
    table_lines: list[str] = []

    list_stack: list[tuple[str, int]] = []
    li_open = False

    in_blockquote = False
    quote_lines: list[str] = []

    in_math = False
    math_lines: list[str] = []

    heading_ids: dict[str, int] = {}
    h2_counter = 0
    h3_counter = 0

    def close_lists(to_indent: int = -1) -> None:
        nonlocal li_open
        if li_open:
            html_out.append("</li>")
            li_open = False
        while list_stack and list_stack[-1][1] > to_indent:
            html_out.append(f"</{list_stack.pop()[0]}>")
            if list_stack:
                html_out.append("</li>")

    def flush_quote() -> None:
        nonlocal in_blockquote, quote_lines
        if in_blockquote:
            quote_content = "<br />".join(inline_format(l) for l in quote_lines)
            html_out.append(f'<blockquote class="doc-quote">{quote_content}</blockquote>')
            in_blockquote = False
            quote_lines = []

    def flush_table() -> None:
        nonlocal in_table, table_lines
        if in_table and table_lines:
            header_cols = [c.strip() for c in table_lines[0].strip("|").split("|")]
            body_rows = []
            for row_line in table_lines[2:]:
                if not row_line.strip():
                    continue
                body_rows.append([c.strip() for c in row_line.strip("|").split("|")])

            table_html = ['<div class="table-wrapper"><table class="doc-table"><thead><tr>']
            for hc in header_cols:
                table_html.append(f"<th>{inline_format(hc)}</th>")
            table_html.append("</tr></thead><tbody>")
            for row in body_rows:
                table_html.append("<tr>")
                for cell in row:
                    table_html.append(f"<td>{inline_format(cell)}</td>")
                table_html.append("</tr>")
            table_html.append("</tbody></table></div>")
            html_out.append("".join(table_html))
        in_table = False
        table_lines = []

    def flush_math() -> None:
        nonlocal in_math, math_lines
        if in_math:
            formula = "\n".join(math_lines).strip()
            html_out.append(f'<p class="doc-math">$${html.escape(formula)}$$</p>')
            in_math = False
            math_lines = []

    def flush_blocks() -> None:
        close_lists()
        flush_quote()
        flush_table()
        flush_math()

    def unique_id(base: str) -> str:
        count = heading_ids.get(base, 0)
        heading_ids[base] = count + 1
        return base if count == 0 else f"{base}-{count + 1}"

    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if stripped.startswith("```"):
            flush_blocks()
            if in_code_block:
                raw_code = "\n".join(code_lines)
                escaped_code = html.escape(raw_code)
                display_lang = code_lang if code_lang else "TEXT"
                html_out.append(
                    f'''
<div class="code-block-wrapper">
  <div class="code-block-header">
    <span class="code-lang-tag">{html.escape(display_lang.upper())}</span>
    <button class="code-copy-btn" onclick="copyCodeBlock(this)">复制</button>
  </div>
  <pre><code class="language-{html.escape(display_lang)}">{escaped_code}</code></pre>
</div>'''
                )
                in_code_block = False
                code_lines = []
                code_lang = ""
            else:
                in_code_block = True
                code_lang = stripped[3:].strip()
                code_lines = []
            i += 1
            continue

        if in_code_block:
            code_lines.append(line)
            i += 1
            continue

        if stripped == "$$" or (stripped.startswith("$$") and stripped.endswith("$$") and len(stripped) > 4):
            flush_blocks()
            if stripped == "$$":
                in_math = True
                math_lines = []
            else:
                html_out.append(f'<p class="doc-math">{html.escape(stripped)}</p>')
            i += 1
            continue

        if in_math:
            if stripped == "$$":
                flush_math()
            else:
                math_lines.append(stripped)
            i += 1
            continue

        if stripped.startswith(">"):
            close_lists()
            flush_table()
            in_blockquote = True
            quote_lines.append(stripped[1:].strip())
            i += 1
            continue
        if in_blockquote:
            flush_quote()

        if "|" in stripped and stripped.startswith("|") and stripped.endswith("|"):
            close_lists()
            flush_quote()
            in_table = True
            table_lines.append(stripped)
            i += 1
            continue
        if in_table:
            flush_table()

        if not stripped:
            # Keep lists open across blank lines so nested items stay nested.
            flush_quote()
            flush_table()
            flush_math()
            i += 1
            continue

        if stripped in ("---", "----", "***"):
            flush_blocks()
            html_out.append('<hr class="doc-divider" />')
            i += 1
            continue

        if stripped.startswith("#"):
            flush_blocks()
            level = len(stripped.split()[0])
            heading_text = stripped[level:].strip()

            if level == 1:
                i += 1
                continue

            if level == 2 and "目录" in heading_text:
                i += 1
                while i < n and not lines[i].strip().startswith("##") and lines[i].strip() != "---":
                    i += 1
                if i < n and lines[i].strip() == "---":
                    i += 1
                continue

            if level == 2:
                h2_counter += 1
                h3_counter = 0
                slug = unique_id(f"sec-{h2_counter}")
                clean_title = re.sub(r"^[一二三四五六七八九十]+[、\s]*", "", heading_text)
                toc_items.append({"level": 2, "id": slug, "title": clean_title, "full": heading_text})
                html_out.append(f'<h2 id="{slug}" class="doc-h2">{inline_format(heading_text)}</h2>')
            elif level == 3:
                h3_counter += 1
                slug = unique_id(f"sec-{h2_counter}-{h3_counter}")
                if "【踩坑" in heading_text:
                    toc_items.append({"level": 3, "id": slug, "title": heading_text, "full": heading_text})
                    callout_html = [
                        f'''
<div id="{slug}" class="callout-box warning">
  <div class="callout-header">
    <span class="callout-icon">⚠️</span>
    <span class="callout-title">{inline_format(heading_text)}</span>
  </div>
  <div class="callout-body">
'''
                    ]
                    i += 1
                    pitfall_lines = []
                    while i < n and not lines[i].strip().startswith("#") and lines[i].strip() != "---":
                        pitfall_lines.append(lines[i])
                        i += 1
                    pitfall_html, _ = parse_markdown("\n".join(pitfall_lines))
                    callout_html.append(pitfall_html)
                    callout_html.append("</div></div>")
                    html_out.append("".join(callout_html))
                    continue
                clean_h3 = re.sub(r"^\d+\.\d+\s*", "", heading_text)
                toc_items.append({"level": 3, "id": slug, "title": clean_h3, "full": heading_text})
                html_out.append(f'<h3 id="{slug}" class="doc-h3">{inline_format(heading_text)}</h3>')
            elif level == 4:
                slug = unique_id(slugify_heading(heading_text, f"h4-{h2_counter}-{h3_counter}-{i}"))
                if "💡" in heading_text or "选型" in heading_text or "解析" in heading_text:
                    html_out.append(
                        f'''
<div class="callout-box tip">
  <div class="callout-header">
    <span class="callout-icon">💡</span>
    <span class="callout-title">{inline_format(heading_text)}</span>
  </div>
</div>'''
                    )
                else:
                    html_out.append(f'<h4 id="{slug}" class="doc-h4">{inline_format(heading_text)}</h4>')
            i += 1
            continue

        img_match = re.match(r"!\[(.*?)\]\((.*?)\)\s*$", stripped)
        if img_match:
            flush_blocks()
            alt = img_match.group(1)
            src = localize_image_src(img_match.group(2))
            html_out.append(
                f'''
<figure class="doc-figure">
  <img src="{html.escape(src, quote=True)}" alt="{html.escape(alt, quote=True)}" loading="lazy" />
  {f"<figcaption>{html.escape(alt)}</figcaption>" if alt else ""}
</figure>'''
            )
            i += 1
            continue

        list_match = re.match(r"^(\s*)([-*]|\d+\.)\s+(.*)$", line)
        if list_match:
            flush_quote()
            flush_table()
            indent = len(list_match.group(1).replace("\t", "  "))
            marker = list_match.group(2)
            item_text = list_match.group(3).strip()
            list_type = "ol" if marker[0].isdigit() else "ul"

            if not list_stack:
                html_out.append(f'<{list_type} class="doc-list">')
                list_stack.append((list_type, indent))
            elif indent > list_stack[-1][1]:
                html_out.append(f'<{list_type} class="doc-list">')
                list_stack.append((list_type, indent))
            else:
                if li_open:
                    html_out.append("</li>")
                    li_open = False
                while list_stack and indent < list_stack[-1][1]:
                    html_out.append(f"</{list_stack.pop()[0]}>")
                    if list_stack:
                        html_out.append("</li>")
                if list_stack and list_stack[-1][0] != list_type:
                    html_out.append(f"</{list_stack.pop()[0]}>")
                    html_out.append(f'<{list_type} class="doc-list">')
                    list_stack.append((list_type, indent))
                elif not list_stack:
                    html_out.append(f'<{list_type} class="doc-list">')
                    list_stack.append((list_type, indent))
            html_out.append(f"<li>{inline_format(item_text)}")
            li_open = True
            i += 1
            continue

        flush_blocks()
        html_out.append(f"<p>{inline_format(stripped)}</p>")
        i += 1

    flush_blocks()
    if in_code_block:
        raise ValueError("Unclosed fenced code block in Markdown source")
    return "\n".join(html_out), toc_items


def sidebar_html(active_slug: str | None) -> str:
    items = []
    for article in ARTICLES:
        active = " active" if article["slug"] == active_slug else ""
        badge = ""
        if article["nav_badge"]:
            badge = (
                f'<span class="nav-pill-badge{article["nav_badge_class"]}">'
                f'{html.escape(article["nav_badge"])}</span>'
            )
        items.append(
            f'''            <a href="{article["slug"]}.html" class="nav-item{active}" data-nav="{article["slug"]}">
              <span class="nav-icon">{article["nav_icon"]}</span>
              <span class="nav-label">{html.escape(article["nav_label"])}</span>
              {badge}
            </a>'''
        )
    nav_articles = "\n".join(items)
    return f'''      <aside class="docs-sidebar" id="docs-sidebar">
        <div class="sidebar-search">
          <span class="search-icon">🔍</span>
          <input type="text" id="sidebar-search-input" placeholder="搜索文档 (Ctrl K)" oninput="filterSidebarNav(this.value)" />
          <kbd>⌘K</kbd>
        </div>

        <div class="sidebar-section-badge">
          <span class="badge-dot"></span>
          <span>硬件知识库导航</span>
        </div>

        <nav class="sidebar-nav" id="sidebar-nav-tree">
          <div class="nav-group">
            <div class="nav-group-title">写在前面</div>
            <a href="../index.html" class="nav-item" data-nav="prologue">
              <span class="nav-icon">📖</span>
              <span class="nav-label">写在前面 / 站点导读</span>
            </a>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">完整工程专著</div>
{nav_articles}
          </div>

          <div class="nav-group">
            <div class="nav-group-title">本页导览</div>
            <a href="../index.html#cards-grid-title" class="nav-item" data-nav="cards">
              <span class="nav-icon">🧭</span>
              <span class="nav-label">研究方向与归档</span>
            </a>
            <a href="../index.html#about" class="nav-item" data-nav="about">
              <span class="nav-icon">📜</span>
              <span class="nav-label">卷末札记与工程哲学</span>
            </a>
          </div>
        </nav>

        <div class="sidebar-footer">
          <button class="footer-theme-toggle" onclick="toggleTheme()">
            <span class="theme-icon">🌙</span>
            <span class="theme-label-text">深色 / 暖纸切换</span>
          </button>
          <a class="footer-link" href="https://github.com/polohu886/khalil-blog" target="_blank" rel="noopener noreferrer">Repo ↗</a>
        </div>
      </aside>'''


def seo_head(title: str, description: str, canonical: str, og_type: str, og_title: str) -> str:
    return f'''    <meta charset="UTF-8" />
    <script>
      (function() {{
        try {{
          var saved = localStorage.getItem("khalil-theme") || "light";
          document.documentElement.setAttribute("data-theme", saved);
        }} catch (e) {{}}
      }})();
    </script>
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="{html.escape(description, quote=True)}" />
    <meta name="author" content="Khalil" />
    <meta name="theme-color" content="#fbf9f5" />
    <title>{html.escape(title)}</title>
    <link rel="canonical" href="{html.escape(canonical, quote=True)}" />
    <link rel="alternate" type="application/rss+xml" title="{html.escape(SITE_NAME, quote=True)}" href="../feed.xml" />
    <meta property="og:type" content="{og_type}" />
    <meta property="og:site_name" content="Khalil" />
    <meta property="og:locale" content="zh_CN" />
    <meta property="og:title" content="{html.escape(og_title, quote=True)}" />
    <meta property="og:description" content="{html.escape(description, quote=True)}" />
    <meta property="og:url" content="{html.escape(canonical, quote=True)}" />
    <meta name="twitter:card" content="summary" />
    <meta name="twitter:title" content="{html.escape(og_title, quote=True)}" />
    <meta name="twitter:description" content="{html.escape(description, quote=True)}" />
    <link rel="icon" type="image/svg+xml" href="../assets/favicon.svg" />
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@500;600;700;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="../assets/vendor/katex/katex.min.css" />
    <link rel="stylesheet" href="../styles.css?v={ASSET_VERSION}" />'''


def render_article(article: dict) -> None:
    source_path = POSTS_DIR / article["source"]
    target_path = ARTICLES_DIR / f"{article['slug']}.html"
    raw_md = source_path.read_text(encoding="utf-8")
    body_html, toc_items = parse_markdown(raw_md)

    toc_html = []
    for item in toc_items:
        cls = "toc-link level-2" if item["level"] == 2 else "toc-link level-3"
        toc_html.append(f'<a href="#{item["id"]}" class="{cls}">{html.escape(item["title"])}</a>')
    toc_str = "\n".join(toc_html) or '<a href="#main-content" class="toc-link level-2">正文</a>'

    meta_row = '\n              <span class="meta-sep">/</span>\n              '.join(
        f'<span class="meta-tag">{html.escape(tag)}</span>' for tag in article["meta_tags"]
    )
    canonical = f"{SITE_URL}/articles/{article['slug']}.html"
    escaped_raw_md = html.escape(raw_md)

    page_html = f'''<!doctype html>
<html lang="zh-CN">
  <head>
{seo_head(article["page_title"], article["description"], canonical, "article", article["og_title"])}
  </head>
  <body data-root="../">
    <div class="reading-progress-track" aria-hidden="true">
      <div class="reading-progress-bar" id="reading-progress"></div>
    </div>

    <header class="docs-topbar">
      <div class="topbar-left">
        <button class="sidebar-toggle-btn" id="sidebar-toggle" aria-label="切换侧边栏">
          <span class="icon-menu">☰</span>
        </button>
        <a class="brand-link" href="../index.html">
          <span class="brand-title">Khalil</span>
          <span class="brand-sub">工程手记</span>
        </a>
      </div>
      <div class="topbar-right">
        <button class="theme-switch-btn" onclick="toggleTheme()" title="切换明暗主题">
          <span class="theme-icon">🌙</span>
        </button>
        <a class="github-btn" href="https://github.com/polohu886" target="_blank" rel="noopener noreferrer">
          GitHub ↗
        </a>
      </div>
    </header>

    <div class="docs-layout">
{sidebar_html(article["slug"])}

      <main class="docs-main" id="main-content">
        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="copyMarkdownDoc()">
              <span class="btn-icon">📋</span>
              <span>Copy Markdown</span>
            </button>
            <a class="doc-btn" href="../posts/{article["source"]}" download="{article["source"]}">
              <span class="btn-icon">💾</span>
              <span>下载 MD 原文</span>
            </a>
            <button class="doc-btn" onclick="window.print()">
              <span class="btn-icon">📄</span>
              <span>Export PDF</span>
            </button>
          </div>
          <div class="action-right">
            <a class="doc-btn doc-btn-outline" href="https://github.com/polohu886/khalil-blog" target="_blank" rel="noopener noreferrer">
              <span>View Source ↗</span>
            </a>
          </div>
        </div>

        <article class="article-content">
          <header class="article-title-block">
            <div class="article-meta-row">
              {meta_row}
            </div>
            <h1 class="article-main-title">{html.escape(article["title"])}</h1>
            <p class="article-abstract">
              {html.escape(article["abstract"])}
            </p>
          </header>

          <div class="callout-box warning">
            <div class="callout-header">
              <span class="callout-icon">⚠️</span>
              <span class="callout-title">{html.escape(article["callout_title"])}</span>
            </div>
            <div class="callout-body">
              <p>{html.escape(article["callout_body"])}</p>
            </div>
          </div>

          <div class="article-body-html" id="rendered-content">
{body_html}
          </div>

          <footer class="article-footer-box">
            <div class="footer-sign">
              <span class="footer-mark">§</span>
              <span>2026 Khalil Engineering Monograph · Hangzhou, China · All Rights Reserved</span>
            </div>
          </footer>
        </article>
      </main>

      <aside class="docs-toc" id="docs-toc">
        <div class="toc-header">
          <span>本页内容</span>
        </div>
        <nav class="toc-nav" id="toc-nav-list">
{toc_str}
        </nav>
        <div class="toc-footer">
          <a class="back-top-link" href="#main-content">回到顶部 ↑</a>
        </div>
      </aside>
    </div>

    <script type="text/plain" id="raw-markdown-content">{escaped_raw_md}</script>
    <script src="../assets/vendor/katex/katex.min.js"></script>
    <script src="../assets/vendor/katex/auto-render.min.js"></script>
    <script src="../assets/site.js?v={ASSET_VERSION}"></script>
  </body>
</html>
'''
    ARTICLES_DIR.mkdir(exist_ok=True)
    target_path.write_bytes(page_html.replace("\n", "\r\n").encode("utf-8"))
    print(f"Generated {target_path.relative_to(WORKSPACE_DIR)} ({target_path.stat().st_size} bytes)")


def write_legacy_markdown_js() -> None:
    lcd = next(a for a in ARTICLES if a["slug"] == "fpga-lcd-sd-card-image-display")
    raw_md = (POSTS_DIR / lcd["source"]).read_text(encoding="utf-8")
    payload = "window.ARTICLE_MARKDOWN = " + json.dumps(raw_md, ensure_ascii=False) + ";\n"
    out = POSTS_DIR / "fpga-lcd-sd-card-image-display.data.js"
    out.write_bytes(payload.replace("\n", "\r\n").encode("utf-8"))
    print(f"Updated {out.relative_to(WORKSPACE_DIR)}")


def write_sitemap() -> None:
    urls = [
        (f"{SITE_URL}/", "2026-10-01", "weekly", "1.0"),
    ]
    for article in ARTICLES:
        urls.append(
            (
                f"{SITE_URL}/articles/{article['slug']}.html",
                article["date"],
                "monthly",
                "0.8",
            )
        )
    parts = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">',
    ]
    for loc, lastmod, freq, priority in urls:
        parts.extend(
            [
                "  <url>",
                f"    <loc>{html.escape(loc)}</loc>",
                f"    <lastmod>{lastmod}</lastmod>",
                f"    <changefreq>{freq}</changefreq>",
                f"    <priority>{priority}</priority>",
                "  </url>",
            ]
        )
    parts.append("</urlset>")
    path = WORKSPACE_DIR / "sitemap.xml"
    path.write_text("\n".join(parts) + "\n", encoding="utf-8")
    print(f"Generated {path.name}")


def write_feed() -> None:
    latest = max(datetime.strptime(article["date"], "%Y-%m-%d") for article in ARTICLES).replace(tzinfo=timezone.utc)
    items = []
    for article in ARTICLES:
        pub = datetime.strptime(article["date"], "%Y-%m-%d").replace(tzinfo=timezone.utc)
        link = f"{SITE_URL}/articles/{article['slug']}.html"
        items.append(
            f"""    <item>
      <title>{html.escape(article["title"])}</title>
      <link>{html.escape(link)}</link>
      <guid isPermaLink="true">{html.escape(link)}</guid>
      <pubDate>{format_datetime(pub)}</pubDate>
      <description>{html.escape(article["description"])}</description>
    </item>"""
        )
    feed = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">
  <channel>
    <title>{html.escape(SITE_NAME)}</title>
    <link>{SITE_URL}/</link>
    <description>{html.escape(SITE_DESCRIPTION)}</description>
    <language>zh-CN</language>
    <lastBuildDate>{format_datetime(latest)}</lastBuildDate>
    <atom:link href="{SITE_URL}/feed.xml" rel="self" type="application/rss+xml" />
{chr(10).join(items)}
  </channel>
</rss>
"""
    path = WORKSPACE_DIR / "feed.xml"
    path.write_text(feed, encoding="utf-8")
    print(f"Generated {path.name}")


def write_cname() -> None:
    path = WORKSPACE_DIR / "CNAME"
    path.write_text("polohu.page\n", encoding="utf-8")
    print("Wrote CNAME")


def main() -> None:
    for article in ARTICLES:
        render_article(article)
    write_legacy_markdown_js()
    write_sitemap()
    write_feed()
    write_cname()
    print("Build completed successfully.")


if __name__ == "__main__":
    main()

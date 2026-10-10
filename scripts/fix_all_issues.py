# -*- coding: utf-8 -*-
"""
scripts/fix_all_issues.py
Addresses the user's three key questions:
1. "这里面是不是还有很多没有写的":
   - Clarifies content status: 2 published monographs (Zynq FIR & GOWIN LCD) vs 4 cards (Architecture, Bus, Algo, EDA).
   - Adds semantic badges in sidebar: [全文] for full articles, [卡片] for cards.
2. "为什么这个工程文档里有一个可以下载md文档 有一个却不行":
   - Adds "📋 复制 Markdown" AND "💾 下载 MD 原文" (direct download of posts/*.md) to BOTH articles!
3. "还有为什么选中的永远在第一个":
   - Fixes left sidebar active state logic:
     * On index.html: click handler instantly moves .active to clicked item.
     * Real-time scrollspy updates left sidebar .nav-item.active as user scrolls down!
     * Fixes text truncation: widens sidebar to 290px, removes ellipsis, allows clean natural wrapping.
"""

import os
import re
import html

WORKSPACE_DIR = r"E:\myweb\khalil-blog"
INDEX_PATH = os.path.join(WORKSPACE_DIR, "index.html")
LCD_HTML_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-lcd-sd-card-image-display.html")
ZYNQ_HTML_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-zynq-fir-filter.html")
CSS_PATH = os.path.join(WORKSPACE_DIR, "styles.css")

# =========================================================================
# 1. Update styles.css: widen sidebar, fix text truncation, improve active state
# =========================================================================
with open(CSS_PATH, "r", encoding="utf-8") as f:
    css_text = f.read()

# Replace sidebar width and nav-label rules
css_text = re.sub(
    r'\.docs-sidebar\s*\{[^}]*width:\s*270px;[^}]*\}',
    '''.docs-sidebar {
  width: 295px;
  min-width: 295px;
  max-width: 295px;
  background: var(--sidebar-bg);
  border-right: 1px solid var(--sidebar-border);
  position: sticky;
  top: 0;
  height: 100vh;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  padding: 24px 16px;
  box-sizing: border-box;
}''',
    css_text
)

# Fix nav-item and nav-label wrapping
old_nav_item_rules = """.nav-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 7px 10px;
  border-radius: var(--radius-sm);
  font-size: 13.5px;
  color: var(--ink-body);
  transition: all var(--transition-fast);
  margin-bottom: 3px;
  text-decoration: none;
}

.nav-item:hover {
  background: var(--sidebar-item-hover);
  color: var(--ink-black);
}

.nav-item.active {
  background: var(--active-pill-bg);
  color: var(--active-pill-text);
  font-weight: 600;
}

.nav-icon {
  font-size: 14px;
}

.nav-label {
  flex-grow: 1;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}"""

new_nav_item_rules = """.nav-item {
  display: flex;
  align-items: flex-start;
  gap: 8px;
  padding: 8px 10px;
  border-radius: var(--radius-sm);
  font-size: 13px;
  line-height: 1.45;
  color: var(--ink-body);
  transition: all var(--transition-fast);
  margin-bottom: 3px;
  text-decoration: none;
}

.nav-item:hover {
  background: var(--sidebar-item-hover);
  color: var(--ink-black);
}

.nav-item.active {
  background: var(--active-pill-bg) !important;
  color: var(--active-pill-text) !important;
  font-weight: 600;
}

.nav-item.active .nav-label {
  color: var(--active-pill-text) !important;
}

.nav-icon {
  font-size: 14px;
  margin-top: 1px;
  flex-shrink: 0;
}

.nav-label {
  flex-grow: 1;
  white-space: normal;
  word-break: break-word;
  color: inherit;
}

.nav-pill-badge {
  font-family: "DM Mono", monospace;
  font-size: 9px;
  padding: 2px 6px;
  border-radius: var(--radius-pill);
  background: var(--terracotta);
  color: #ffffff;
  font-weight: 700;
  flex-shrink: 0;
  margin-top: 2px;
  line-height: 1;
}

.nav-pill-badge.badge-outline {
  background: transparent;
  color: var(--ink-dim);
  border: 1px solid var(--line-card);
  font-weight: 500;
}"""

if old_nav_item_rules in css_text:
    css_text = css_text.replace(old_nav_item_rules, new_nav_item_rules)
else:
    css_text += "\n" + new_nav_item_rules

with open(CSS_PATH, "w", encoding="utf-8") as f:
    f.write(css_text)
print("Updated styles.css successfully!")

# =========================================================================
# 2. Update fpga-lcd-sd-card-image-display.html: Add Copy & Download MD
# =========================================================================
with open(os.path.join(WORKSPACE_DIR, "posts", "fpga-lcd-sd-card-image-display.md"), "r", encoding="utf-8") as f:
    lcd_raw_md = f.read()
escaped_lcd_md = html.escape(lcd_raw_md)

with open(LCD_HTML_PATH, "r", encoding="utf-8") as f:
    lcd_html = f.read()

# Update action bar to include Copy Markdown and Download MD
old_lcd_action = """        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="window.print()">
              <span class="btn-icon">📄</span>
              <span>Export PDF</span>
            </button>
          </div>
          <div class="action-right">
            <a class="doc-btn doc-btn-outline" href="https://github.com/polohu886" target="_blank">
              <span>View Source ↗</span>
            </a>
          </div>
        </div>"""

new_lcd_action = """        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="copyMarkdownDoc()">
              <span class="btn-icon">📋</span>
              <span>Copy Markdown</span>
            </button>
            <a class="doc-btn" href="../posts/fpga-lcd-sd-card-image-display.md" download="fpga-lcd-sd-card-image-display.md">
              <span class="btn-icon">💾</span>
              <span>下载 MD 原文</span>
            </a>
            <button class="doc-btn" onclick="window.print()">
              <span class="btn-icon">📄</span>
              <span>Export PDF</span>
            </button>
          </div>
          <div class="action-right">
            <a class="doc-btn doc-btn-outline" href="https://github.com/polohu886" target="_blank">
              <span>View Source ↗</span>
            </a>
          </div>
        </div>"""

if old_lcd_action in lcd_html:
    lcd_html = lcd_html.replace(old_lcd_action, new_lcd_action)

# Add raw markdown script tag before </head> or before </body>
if "id=\"raw-markdown-content\"" not in lcd_html:
    lcd_html = lcd_html.replace(
        "</body>",
        f"<script type=\"text/plain\" id=\"raw-markdown-content\">{escaped_lcd_md}</script>\n</body>"
    )

# Add copy function in script
if "function copyMarkdownDoc()" not in lcd_html:
    lcd_html = lcd_html.replace(
        "function toggleTheme()",
        """function copyMarkdownDoc() {
        var rawText = document.getElementById("raw-markdown-content").textContent;
        navigator.clipboard.writeText(rawText).then(function() {
          alert("✓ GOWIN LCD 驱动 Markdown 全文已成功复制到剪贴板！");
        }).catch(function(err) {
          console.error("复制失败:", err);
        });
      }

      function toggleTheme()"""
    )

# Update sidebar in lcd html with badges
old_lcd_sidebar = """          <div class="nav-group">
            <div class="nav-group-title">FPGA 与硬件工程</div>
            <a href="fpga-lcd-sd-card-image-display.html" class="nav-item active">
              <span class="nav-icon">⚡</span>
              <span class="nav-label">GOWIN LCD 显示 SD 卡图片</span>
            </a>
            <a href="fpga-zynq-fir-filter.html" class="nav-item">
              <span class="nav-icon">🔬</span>
              <span class="nav-label">Zynq-7000 动态任意 FIR 滤波器</span>
              <span class="nav-pill-badge">NEW</span>
            </a>
          </div>"""

new_lcd_sidebar = """          <div class="nav-group">
            <div class="nav-group-title">FPGA 与硬件工程</div>
            <a href="fpga-zynq-fir-filter.html" class="nav-item">
              <span class="nav-icon">🔬</span>
              <span class="nav-label">Zynq-7000 动态任意 FIR 滤波器</span>
              <span class="nav-pill-badge">NEW</span>
            </a>
            <a href="fpga-lcd-sd-card-image-display.html" class="nav-item active">
              <span class="nav-icon">⚡</span>
              <span class="nav-label">GOWIN LCD 显示 SD 卡图片</span>
              <span class="nav-pill-badge badge-outline">全文</span>
            </a>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">体系结构与总线</div>
            <a href="../index.html#card-arch" class="nav-item">
              <span class="nav-icon">🏛️</span>
              <span class="nav-label">计算机体系结构手记</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
            <a href="../index.html#card-bus" class="nav-item">
              <span class="nav-icon">🔌</span>
              <span class="nav-label">总线协议与物理层通信</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">算法与工具链</div>
            <a href="../index.html#card-algo" class="nav-item">
              <span class="nav-icon">🧮</span>
              <span class="nav-label">算法演练与时空复杂度</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
            <a href="../index.html#card-eda" class="nav-item">
              <span class="nav-icon">🛠️</span>
              <span class="nav-label">EDA 工具链与仿真流</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">理论科普与札记</div>
            <a href="../index.html#about" class="nav-item">
              <span class="nav-icon">📜</span>
              <span class="nav-label">硬件工程哲学与底层认知</span>
              <span class="nav-pill-badge badge-outline">札记</span>
            </a>
          </div>"""

# Replace in lcd_html
lcd_html = re.sub(r'<div class="nav-group">\s*<div class="nav-group-title">FPGA 与硬件工程</div>[\s\S]*?<div class="sidebar-footer">', new_lcd_sidebar + '\n        </div>\n\n        <div class="sidebar-footer">', lcd_html)

with open(LCD_HTML_PATH, "w", encoding="utf-8") as f:
    f.write(lcd_html)
print("Updated fpga-lcd-sd-card-image-display.html with download & badges successfully!")


# =========================================================================
# 3. Update fpga-zynq-fir-filter.html: Add Download MD button and badges
# =========================================================================
with open(ZYNQ_HTML_PATH, "r", encoding="utf-8") as f:
    zynq_html = f.read()

old_zynq_action = """        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="copyMarkdownDoc()">
              <span class="btn-icon">📋</span>
              <span>Copy Markdown</span>
            </button>
            <button class="doc-btn" onclick="window.print()">
              <span class="btn-icon">📄</span>
              <span>Export PDF</span>
            </button>
          </div>"""

new_zynq_action = """        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="copyMarkdownDoc()">
              <span class="btn-icon">📋</span>
              <span>Copy Markdown</span>
            </button>
            <a class="doc-btn" href="../posts/fpga-zynq-fir-filter.md" download="fpga-zynq-fir-filter.md">
              <span class="btn-icon">💾</span>
              <span>下载 MD 原文</span>
            </a>
            <button class="doc-btn" onclick="window.print()">
              <span class="btn-icon">📄</span>
              <span>Export PDF</span>
            </button>
          </div>"""

if old_zynq_action in zynq_html:
    zynq_html = zynq_html.replace(old_zynq_action, new_zynq_action)

# Update sidebar in zynq html
zynq_html = re.sub(r'<div class="nav-group">\s*<div class="nav-group-title">FPGA 与硬件工程</div>[\s\S]*?<div class="sidebar-footer">', new_lcd_sidebar.replace('class="nav-item active"', 'class="nav-item"').replace('class="nav-item"><span class="nav-icon">🔬</span>', 'class="nav-item active"><span class="nav-icon">🔬</span>') + '\n        </div>\n\n        <div class="sidebar-footer">', zynq_html)

with open(ZYNQ_HTML_PATH, "w", encoding="utf-8") as f:
    f.write(zynq_html)
print("Updated fpga-zynq-fir-filter.html with download & badges successfully!")


# =========================================================================
# 4. Update index.html: Unique card IDs, dynamic click/scroll active highlight
# =========================================================================
INDEX_FIXED_HTML = """<!doctype html>
<html lang="zh-CN" data-theme="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="Khalil 的个人工程典籍与硬件手记，记录数字逻辑设计、FPGA 实战、DSP 与底层体系结构推演。" />
    <title>Khalil — Digital Systems & Engineering Monograph</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@500;600;700;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="styles.css?v=20261002.v3" />
  </head>
  <body>
    <!-- 顶部全宽阅读进度条 -->
    <div class="reading-progress-track" aria-hidden="true">
      <div class="reading-progress-bar" id="reading-progress"></div>
    </div>

    <!-- 顶部移动端紧凑导航栏 -->
    <header class="docs-topbar">
      <div class="topbar-left">
        <button class="sidebar-toggle-btn" id="sidebar-toggle" aria-label="切换侧边栏">
          <span class="icon-menu">☰</span>
        </button>
        <a class="brand-link" href="index.html">
          <span class="brand-title">Khalil</span>
          <span class="brand-sub">工程典籍</span>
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

    <!-- 三栏文档知识库布局体系 (参考用户截图：左侧分类 + 中间阅读 + 右侧TOC) -->
    <div class="docs-layout">
      <!-- =================================================================
           左栏：分类导航树 (Categories Sidebar)
           ================================================================= -->
      <aside class="docs-sidebar" id="docs-sidebar">
        <!-- 搜索框 -->
        <div class="sidebar-search">
          <span class="search-icon">🔍</span>
          <input type="text" id="sidebar-search-input" placeholder="搜索文档 (Ctrl K)" oninput="filterSidebarNav(this.value)" />
          <kbd>⌘K</kbd>
        </div>

        <!-- 专栏分类标识 -->
        <div class="sidebar-section-badge">
          <span class="badge-dot"></span>
          <span>硬件知识库导航</span>
        </div>

        <!-- 分类目录树 -->
        <nav class="sidebar-nav" id="sidebar-nav-tree">
          <!-- 分类 0: 卷首 -->
          <div class="nav-group">
            <div class="nav-group-title">写在前面</div>
            <a href="#prologue" class="nav-item active" data-nav="prologue">
              <span class="nav-icon">📖</span>
              <span class="nav-label">写在前面 / 站点导读</span>
            </a>
          </div>

          <!-- 分类 1: FPGA 与数字信号处理 (完整长文) -->
          <div class="nav-group">
            <div class="nav-group-title">FPGA 与硬件工程</div>
            <a href="articles/fpga-zynq-fir-filter.html" class="nav-item" data-nav="zynq">
              <span class="nav-icon">🔬</span>
              <span class="nav-label">Zynq-7000 动态任意 FIR 滤波器</span>
              <span class="nav-pill-badge">NEW</span>
            </a>
            <a href="articles/fpga-lcd-sd-card-image-display.html" class="nav-item" data-nav="gowin">
              <span class="nav-icon">⚡</span>
              <span class="nav-label">GOWIN LCD 显示 SD 卡图片</span>
              <span class="nav-pill-badge badge-outline">全文</span>
            </a>
          </div>

          <!-- 分类 2: 体系结构与总线 (专题卡片) -->
          <div class="nav-group">
            <div class="nav-group-title">体系结构与总线</div>
            <a href="#card-arch" class="nav-item" data-nav="card-arch">
              <span class="nav-icon">🏛️</span>
              <span class="nav-label">计算机体系结构手记</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
            <a href="#card-bus" class="nav-item" data-nav="card-bus">
              <span class="nav-icon">🔌</span>
              <span class="nav-label">总线协议与物理层通信</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
          </div>

          <!-- 分类 3: 算法与工具链 (专题卡片) -->
          <div class="nav-group">
            <div class="nav-group-title">算法与工具链</div>
            <a href="#card-algo" class="nav-item" data-nav="card-algo">
              <span class="nav-icon">🧮</span>
              <span class="nav-label">算法演练与时空复杂度</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
            <a href="#card-eda" class="nav-item" data-nav="card-eda">
              <span class="nav-icon">🛠️</span>
              <span class="nav-label">EDA 工具链与仿真流</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
          </div>

          <!-- 分类 4: 卷末札记 -->
          <div class="nav-group">
            <div class="nav-group-title">理论科普与札记</div>
            <a href="#about" class="nav-item" data-nav="about">
              <span class="nav-icon">📜</span>
              <span class="nav-label">硬件工程哲学与底层认知</span>
              <span class="nav-pill-badge badge-outline">札记</span>
            </a>
          </div>
        </nav>

        <!-- 底部模式切换与链接 -->
        <div class="sidebar-footer">
          <button class="footer-theme-toggle" onclick="toggleTheme()">
            <span class="theme-icon">🌙</span>
            <span class="theme-label-text">深色 / 暖纸切换</span>
          </button>
          <a class="footer-link" href="https://github.com/polohu886" target="_blank">GitHub</a>
        </div>
      </aside>

      <!-- =================================================================
           中栏：主阅读与工程图版区 (Main Content)
           ================================================================= -->
      <main class="docs-main" id="main-content">
        <!-- 顶部操作条 -->
        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="copyIntroText()">
              <span class="btn-icon">📋</span>
              <span>Copy Intro</span>
            </button>
            <button class="doc-btn" onclick="window.print()">
              <span class="btn-icon">📄</span>
              <span>Export PDF</span>
            </button>
          </div>
          <div class="action-right">
            <a class="doc-btn doc-btn-outline" href="https://github.com/polohu886" target="_blank">
              <span>View GitHub ↗</span>
            </a>
          </div>
        </div>

        <!-- 卷首题头 -->
        <header class="article-title-block" id="prologue">
          <div class="article-meta-row">
            <span class="meta-tag">FOLIO 2026</span>
            <span class="meta-sep">/</span>
            <span class="meta-tag">HANGZHOU</span>
            <span class="meta-sep">/</span>
            <span class="meta-tag">UNDERGRADUATE HARDWARE RESEARCH</span>
          </div>
          <h1 class="article-main-title">
            探索底层硬件与逻辑架构，<br />
            <i>认真沉淀每一次思考。</i>
          </h1>
          <p class="article-abstract">
            你好，我是 Khalil。一名在杭州求学的工科本科生。专注数字逻辑设计（FPGA / Verilog HDL）、高速模数采集与信号处理、通信物理层总线，以及计算机体系结构自底向上的推演复盘。
          </p>
        </header>

        <!-- 警告提示盒：情况说明 (Matching reference image) -->
        <div class="callout-box warning" id="notice">
          <div class="callout-header">
            <span class="callout-icon">⚠️</span>
            <span class="callout-title">站点架构与文献分类说明</span>
          </div>
          <div class="callout-body">
            <p>本站采用<strong>“左侧分类树 + 中间沉浸阅读 + 右侧本页内容 TOC”</strong>的典籍知识库架构。其中带 <strong>[NEW]</strong> 或 <strong>[全文]</strong> 标签的条目已包含数万字完整工程长文复盘，并支持<strong>一键复制代码、在线复制 Markdown 与下载 MD 原文</strong>；其余条目以精要卡片归档，深度长篇专著正按体系稳步增补中。</p>
          </div>
        </div>

        <!-- 第一章：工程图版 (CHAPTER 01 / ENGINEERING PLATES) -->
        <section id="projects">
          <h2 class="doc-h2" id="chapter-01">CHAPTER 01 / 硬件工程图版</h2>

          <!-- 核心主打项目 1: Zynq-7000 动态任意 FIR 滤波器 (NEW) -->
          <article class="plate-featured-card" id="plate-zynq" style="margin-bottom: 24px;">
            <div class="plate-top">
              <span class="plate-num">PLATE I. ZYNQ-7000 + ADA107 DSP PIPELINE</span>
              <span class="plate-year">2026.10 · CASE STUDY (NEW)</span>
            </div>

            <h3 style="margin-top: 8px;">基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现</h3>
            <p class="plate-summary">
              基于 Xilinx XC7Z020 平台与高速模数子卡 ADA107，实现 50 MSPS 实时采样与 400 阶偶对称 FIR 滤波流水线。系统支持 Python 上位机自适应 0 dB 通带归一化、ARM PS 端四段式单拍安全重载握手，以及 180° 反相双时钟架构彻底规避亚稳态。
            </p>

            <!-- 嵌入式方框：规格参数表 -->
            <div class="specs-box">
              <div class="spec-line">
                <span class="spec-k">SAMPLING RATE:</span>
                <span class="spec-v">50 MSPS (3PA1030 ADC / 3PD5651E DAC)</span>
              </div>
              <div class="spec-line">
                <span class="spec-k">FILTER SPECS:</span>
                <span class="spec-v">400-Tap Linear Phase Even-Symmetric</span>
              </div>
              <div class="spec-line">
                <span class="spec-k">ONLINE RELOAD:</span>
                <span class="spec-v">UART Stream to AXI GPIO Handshake</span>
              </div>
              <div class="spec-line">
                <span class="spec-k">GAIN CONTROL:</span>
                <span class="spec-v">Adaptive 0 dB Normalization & Dynamic Shift</span>
              </div>
            </div>

            <div class="plate-bottom">
              <div class="tag-list">
                <span class="tag-chip">Zynq-7000</span>
                <span class="tag-chip">FIR Compiler 7.2</span>
                <span class="tag-chip">AXI GPIO</span>
                <span class="tag-chip">Python host</span>
                <span class="tag-chip">MMCM 180°</span>
              </div>
              <a class="plate-btn" href="articles/fpga-zynq-fir-filter.html">
                阅读整卷专著复盘 (1400+行) →
              </a>
            </div>
          </article>

          <!-- 核心主打项目 2: 高云 GW1NR-9C LCD 显示 SD 卡图片 -->
          <article class="plate-featured-card" id="plate-gowin" style="margin-bottom: 24px;">
            <div class="plate-top">
              <span class="plate-num">PLATE II. GW1NR-9C HARDWARE PIPELINE</span>
              <span class="plate-year">2026.09 · CASE STUDY</span>
            </div>

            <h3 style="margin-top: 8px;">FPGA 驱动 LCD 显示 SD 卡内的图片</h3>
            <p class="plate-summary">
              基于高云 GOWIN 平台，系统性推导 24-bit RGB 显示消隐区同步时序，设计自研 SDIO 4-bit 物理层扇区读取状态机，实现从非易失性存储介质到屏幕驱动的纯硬件零帧延迟流水线。
            </p>

            <!-- 嵌入式方框：规格参数表 -->
            <div class="specs-box">
              <div class="spec-line">
                <span class="spec-k">DISPLAY BUS:</span>
                <span class="spec-v">24-bit RGB @ 480×272</span>
              </div>
              <div class="spec-line">
                <span class="spec-k">PIXEL CLOCK:</span>
                <span class="spec-v">9.00 MHz (PLL Precise)</span>
              </div>
              <div class="spec-line">
                <span class="spec-k">STORAGE PROTOCOL:</span>
                <span class="spec-v">SDIO 4-bit Mode FSM</span>
              </div>
              <div class="spec-line">
                <span class="spec-k">PIPELINE LATENCY:</span>
                <span class="spec-v">Zero-Frame Stream Buffer</span>
              </div>
            </div>

            <div class="plate-bottom">
              <div class="tag-list">
                <span class="tag-chip">Verilog HDL</span>
                <span class="tag-chip">SDIO Physical</span>
                <span class="tag-chip">RGB Timing</span>
                <span class="tag-chip">PLL Synthesis</span>
              </div>
              <a class="plate-btn" href="articles/fpga-lcd-sd-card-image-display.html">
                阅读整卷文献复盘 →
              </a>
            </div>
          </article>

          <!-- 2列方框卡片网格：清晰分割其他实践与笔记 -->
          <h3 class="doc-h3" id="cards-grid-title" style="margin-top: 36px;">工程基底与专题卡片</h3>
          <div class="cards-grid">
            <!-- 卡片 1: 体系结构 -->
            <div class="project-card" id="card-arch">
              <div class="card-top-meta">
                <span class="card-topic-badge">ARCHITECTURE</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">ARCHIVE · 卡片</span>
              </div>
              <h4>计算机体系结构与硬件底座手记</h4>
              <p>梳理 CPU 流水线冒险、分支预测器、Cache 一致性协议与操作系统底层机制，构建自底向上的坚固工程认知。</p>
              <div class="card-foot">
                <span>Architecture · OS</span>
                <span class="card-action-arrow">§</span>
              </div>
            </div>

            <!-- 卡片 2: 通信与总线 -->
            <div class="project-card" id="card-bus">
              <div class="card-top-meta">
                <span class="card-topic-badge">HARDWARE BUS</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">PROTOCOLS · 卡片</span>
              </div>
              <h4>总线协议与物理层通信实践</h4>
              <p>从 SPI、I2C 串行通信到差分信号电平握手，深入解析时钟极性、相位配置与硬件消抖处理。</p>
              <div class="card-foot">
                <span>SPI · I2C · UART</span>
                <span class="card-action-arrow">§</span>
              </div>
            </div>

            <!-- 卡片 3: 算法演练 -->
            <div class="project-card" id="card-algo">
              <div class="card-top-meta">
                <span class="card-topic-badge">ALGORITHMS</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">ONGOING · 卡片</span>
              </div>
              <h4>算法练习与时空复杂度复盘</h4>
              <p>高频核心数据结构、状态机动态规划与图论的严格数学推导，注重状态转移方程的渐进边界与时空复杂度证明。</p>
              <div class="card-foot">
                <span>C++20 · LeetCode</span>
                <span class="card-action-arrow">§</span>
              </div>
            </div>

            <!-- 卡片 4: EDA 与工具链 -->
            <div class="project-card" id="card-eda">
              <div class="card-top-meta">
                <span class="card-topic-badge">TOOLCHAIN</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">DEV EXP · 卡片</span>
              </div>
              <h4>EDA 工具链与数字仿真工作流</h4>
              <p>主流 EDA 软件环境配置、仿真自动化脚本（Makefile / Shell）、Linux 终端套件与协同最佳实践。</p>
              <div class="card-foot">
                <span>Gowin · Vivado · Linux</span>
                <span class="card-action-arrow">§</span>
              </div>
            </div>
          </div>
        </section>

        <!-- 第二章：论述手记 (CHAPTER 02 / MONOGRAPHS & PAPERS) -->
        <section id="writing" style="margin-top: 48px;">
          <h2 class="doc-h2" id="chapter-02">CHAPTER 02 / 论述手记与专著索引</h2>

          <!-- 方框文章卡片 1 (Zynq FIR) -->
          <a class="article-entry-card" href="articles/fpga-zynq-fir-filter.html">
            <div class="article-entry-main">
              <h4>基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现 (NEW)</h4>
              <p>涵盖 50 MSPS 实时采样、400 阶偶对称滤波流水线、自适应 0 dB 增益校正及八大经典踩坑深度复盘。</p>
            </div>
            <div class="article-entry-side">
              <span style="color: var(--terracotta); font-weight: 600;">Oct 01 · 25 min read →</span>
            </div>
          </a>

          <!-- 方框文章卡片 2 (GOWIN LCD) -->
          <a class="article-entry-card" href="articles/fpga-lcd-sd-card-image-display.html">
            <div class="article-entry-main">
              <h4>FPGA实现LCD显示SD卡内的图片（基于GOWIN）</h4>
              <p>从行场消隐区的前沿（Front Porch）与后沿（Back Porch）计算，到 SD 命令控制层状态机 Verilog 代码的逐行剖析与推导。</p>
            </div>
            <div class="article-entry-side">
              <span style="color: var(--terracotta); font-weight: 600;">Sep 04 · 8 min read →</span>
            </div>
          </a>
        </section>

        <!-- 第三章：卷末语与工程哲学 (CHAPTER 03 / MARGINALIA & PHILOSOPHY) -->
        <section id="about" style="margin-top: 48px;">
          <h2 class="doc-h2" id="chapter-03">CHAPTER 03 / 卷末札记与工程哲学</h2>

          <div class="philosophy-card">
            <p>
              在高度抽象的软件时代，我始终对事物底层是如何物理运转的怀有敬畏。从晶体管逻辑门的电平跳变，到通信总线的协议状态机握手，每一种优雅架构的诞生，都是在有限物理资源与约束下的极致权衡。
            </p>
            <p>
              我习惯像书写典籍一样记录自己的技术手记，坚信唯有能够被严密推演、清晰复现的代码与逻辑，才是真正经得起时间检验的知识沉淀。
            </p>
            <p>
              如果你对数字集成电路设计、硬件底层体系结构或算法讨论感兴趣，欢迎前往 <a href="https://github.com/polohu886" target="_blank" rel="noopener noreferrer" style="color: var(--terracotta); border-bottom: 1px solid var(--terracotta); font-weight: 500;">GitHub 档案库</a> 交流与指教。
            </p>
          </div>
        </section>

        <!-- 页脚 -->
        <footer class="monograph-footer">
          <div class="colophon-left">
            <span class="colophon-mark">§</span>
            <span>© 2026 Khalil · Hangzhou, China · Printed Digitally</span>
          </div>
          <div class="colophon-links">
            <a href="https://github.com/polohu886" target="_blank" rel="noopener noreferrer">GitHub</a>
            <a href="#prologue">Top ↑</a>
          </div>
        </footer>
      </main>

      <!-- =================================================================
           右栏：本页内容 (Table of Contents)
           ================================================================= -->
      <aside class="docs-toc" id="docs-toc">
        <div class="toc-header">
          <span>本页内容</span>
        </div>
        <nav class="toc-nav" id="toc-nav-list">
          <a href="#prologue" class="toc-link level-2 active">写在前面</a>
          <a href="#notice" class="toc-link level-3">架构与分类说明</a>
          <a href="#chapter-01" class="toc-link level-2">硬件工程图版</a>
          <a href="#plate-zynq" class="toc-link level-3">Plate I: Zynq FIR (NEW)</a>
          <a href="#plate-gowin" class="toc-link level-3">Plate II: GW1NR-9C LCD</a>
          <a href="#cards-grid-title" class="toc-link level-3">工程基底与专题卡片</a>
          <a href="#chapter-02" class="toc-link level-2">论述手记与专著索引</a>
          <a href="#chapter-03" class="toc-link level-2">卷末札记与工程哲学</a>
        </nav>
        <div class="toc-footer">
          <a class="back-top-link" href="#prologue">回到顶部 ↑</a>
        </div>
      </aside>
    </div>

    <!-- 交互行为脚本 -->
    <script>
      function copyIntroText() {
        var text = document.querySelector(".article-title-block").innerText;
        navigator.clipboard.writeText(text).then(function() {
          alert("✓ 卷首导读已成功复制到剪贴板！");
        });
      }

      function toggleTheme() {
        var html = document.documentElement;
        var current = html.getAttribute("data-theme") || "dark";
        var next = current === "dark" ? "light" : "dark";
        html.setAttribute("data-theme", next);
        localStorage.setItem("khalil-theme", next);
        updateThemeIcons(next);
      }

      function updateThemeIcons(theme) {
        var icons = document.querySelectorAll(".theme-icon");
        icons.forEach(function(icon) {
          icon.textContent = theme === "dark" ? "🌙" : "☀️";
        });
      }

      (function initTheme() {
        var saved = localStorage.getItem("khalil-theme") || "dark";
        document.documentElement.setAttribute("data-theme", saved);
        updateThemeIcons(saved);
      })();

      var sidebarToggle = document.getElementById("sidebar-toggle");
      var sidebar = document.getElementById("docs-sidebar");
      if (sidebarToggle && sidebar) {
        sidebarToggle.addEventListener("click", function() {
          sidebar.classList.toggle("open");
        });
      }

      // 核心修复：点击左侧侧边栏项，立即切换 active 选中状态！
      document.querySelectorAll("#sidebar-nav-tree .nav-item").forEach(function(item) {
        item.addEventListener("click", function() {
          var href = item.getAttribute("href");
          if (href && href.startsWith("#")) {
            document.querySelectorAll("#sidebar-nav-tree .nav-item").forEach(function(el) {
              el.classList.remove("active");
            });
            item.classList.add("active");
          }
        });
      });

      // 滚动监听：双向联动右侧 TOC 与左侧侧边栏！
      window.addEventListener("scroll", function() {
        var winScroll = document.documentElement.scrollTop || document.body.scrollTop;
        var height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        var scrolled = (winScroll / height) * 100;
        var bar = document.getElementById("reading-progress");
        if (bar) bar.style.width = scrolled + "%";

        var sections = [
          {id: "prologue", el: document.getElementById("prologue"), nav: "prologue"},
          {id: "notice", el: document.getElementById("notice"), nav: "prologue"},
          {id: "chapter-01", el: document.getElementById("chapter-01"), nav: "prologue"},
          {id: "card-arch", el: document.getElementById("card-arch"), nav: "card-arch"},
          {id: "card-bus", el: document.getElementById("card-bus"), nav: "card-bus"},
          {id: "card-algo", el: document.getElementById("card-algo"), nav: "card-algo"},
          {id: "card-eda", el: document.getElementById("card-eda"), nav: "card-eda"},
          {id: "chapter-02", el: document.getElementById("chapter-02"), nav: "card-eda"},
          {id: "chapter-03", el: document.getElementById("chapter-03"), nav: "about"},
          {id: "about", el: document.getElementById("about"), nav: "about"}
        ];

        var scrollPos = winScroll + 180;
        var currentSection = null;
        var currentNav = null;
        sections.forEach(function(s) {
          if (s.el && s.el.offsetTop <= scrollPos) {
            currentSection = s.id;
            currentNav = s.nav;
          }
        });

        // 联动右侧 TOC
        if (currentSection) {
          document.querySelectorAll(".toc-link").forEach(function(a) {
            if (a.getAttribute("href") === "#" + currentSection) {
              a.classList.add("active");
            } else {
              a.classList.remove("active");
            }
          });
        }

        // 联动左侧侧边栏导航高亮！
        if (currentNav) {
          document.querySelectorAll("#sidebar-nav-tree .nav-item").forEach(function(item) {
            if (item.getAttribute("data-nav") === currentNav) {
              item.classList.add("active");
            } else if (item.getAttribute("data-nav")) {
              item.classList.remove("active");
            }
          });
        }
      });

      function filterSidebarNav(query) {
        var q = query.trim().toLowerCase();
        var items = document.querySelectorAll("#sidebar-nav-tree .nav-item");
        items.forEach(function(item) {
          var text = item.textContent.toLowerCase();
          if (!q || text.indexOf(q) !== -1) {
            item.style.display = "flex";
          } else {
            item.style.display = "none";
          }
        });
      }
    </script>
  </body>
</html>"""

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(INDEX_FIXED_HTML)
print("Updated index.html with interactive active state & unique card IDs successfully!")

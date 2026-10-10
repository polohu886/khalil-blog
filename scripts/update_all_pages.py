# -*- coding: utf-8 -*-
"""
scripts/update_all_pages.py
Synchronizes index.html and articles/fpga-lcd-sd-card-image-display.html
to adopt the 3-column documentation knowledge-base layout:
- Left Sidebar: Categorized Navigation Tree (分类) with active state
- Middle Reader: Action Bar (Copy, PDF), Callouts, Content Cards
- Right Sidebar: "本页内容" (TOC) with scrollspy
"""

import os
import re

WORKSPACE_DIR = r"E:\myweb\khalil-blog"
INDEX_PATH = os.path.join(WORKSPACE_DIR, "index.html")
LCD_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-lcd-sd-card-image-display.html")

# 1. Update index.html
INDEX_HTML_CONTENT = """<!doctype html>
<html lang="zh-CN" data-theme="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="Khalil 的个人工程典籍与硬件手记，记录数字逻辑设计、FPGA 实战、DSP 与底层体系结构推演。" />
    <title>Khalil — Digital Systems & Engineering Monograph</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@500;600;700;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="styles.css?v=20261002.v2" />
  </head>
  <body>
    <!-- 顶部全宽阅读进度条 -->
    <div class="reading-progress-track" aria-hidden="true">
      <div class="reading-progress-bar" id="reading-progress"></div>
    </div>

    <!-- 顶部移动端紧凑栏 -->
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

    <!-- 三栏文档知识库布局体系 -->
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
            <a href="index.html" class="nav-item active">
              <span class="nav-icon">📖</span>
              <span class="nav-label">写在前面 / 站点导读</span>
            </a>
          </div>

          <!-- 分类 1: FPGA 与数字信号处理 -->
          <div class="nav-group">
            <div class="nav-group-title">FPGA 与硬件工程</div>
            <a href="articles/fpga-zynq-fir-filter.html" class="nav-item">
              <span class="nav-icon">🔬</span>
              <span class="nav-label">Zynq-7000 动态任意 FIR 滤波器</span>
              <span class="nav-pill-badge">NEW</span>
            </a>
            <a href="articles/fpga-lcd-sd-card-image-display.html" class="nav-item">
              <span class="nav-icon">⚡</span>
              <span class="nav-label">GOWIN LCD 显示 SD 卡图片</span>
            </a>
          </div>

          <!-- 分类 2: 体系结构与总线 -->
          <div class="nav-group">
            <div class="nav-group-title">体系结构与总线</div>
            <a href="#projects" class="nav-item">
              <span class="nav-icon">🏛️</span>
              <span class="nav-label">计算机体系结构手记</span>
            </a>
            <a href="#projects" class="nav-item">
              <span class="nav-icon">🔌</span>
              <span class="nav-label">总线协议与物理层通信</span>
            </a>
          </div>

          <!-- 分类 3: 算法与工具链 -->
          <div class="nav-group">
            <div class="nav-group-title">算法与工具链</div>
            <a href="#projects" class="nav-item">
              <span class="nav-icon">🧮</span>
              <span class="nav-label">算法演练与时空复杂度</span>
            </a>
            <a href="#projects" class="nav-item">
              <span class="nav-icon">🛠️</span>
              <span class="nav-label">EDA 工具链与仿真流</span>
            </a>
          </div>

          <!-- 分类 4: 卷末札记 -->
          <div class="nav-group">
            <div class="nav-group-title">理论科普与札记</div>
            <a href="#about" class="nav-item">
              <span class="nav-icon">📜</span>
              <span class="nav-label">硬件工程哲学与底层认知</span>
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
            <p>本站采用<strong>“左侧分类树 + 中间沉浸阅读 + 右侧本页内容 TOC”</strong>的典籍知识库架构，所有硬件实战、时序推导与避坑指南皆通过独立图版卡片与预渲染静态长卷呈现，支持纯离线本地双击秒开与 PDF 导出。</p>
          </div>
        </div>

        <!-- 第一章：工程图版 (CHAPTER 01 / ENGINEERING PLATES) -->
        <section id="projects">
          <h2 class="doc-h2" id="chapter-01">CHAPTER 01 / 硬件工程图版</h2>

          <!-- 核心主打项目 1: Zynq-7000 动态任意 FIR 滤波器 (NEW) -->
          <article class="plate-featured-card" style="margin-bottom: 24px;">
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
          <article class="plate-featured-card" style="margin-bottom: 24px;">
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
          <h3 class="doc-h3" id="cards-grid-title" style="margin-top: 36px;">工程基底与专题演练</h3>
          <div class="cards-grid">
            <!-- 卡片 1: 算法演练 -->
            <div class="project-card">
              <div class="card-top-meta">
                <span class="card-topic-badge">ALGORITHMS</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">ONGOING</span>
              </div>
              <h4>算法练习与时空复杂度复盘</h4>
              <p>高频核心数据结构、状态机动态规划与图论的严格数学推导，注重状态转移方程的渐进边界与时空复杂度证明。</p>
              <div class="card-foot">
                <span>C++20 · LeetCode</span>
                <span class="card-action-arrow">↗</span>
              </div>
            </div>

            <!-- 卡片 2: 体系结构 -->
            <div class="project-card">
              <div class="card-top-meta">
                <span class="card-topic-badge">ARCHITECTURE</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">ARCHIVE</span>
              </div>
              <h4>计算机体系结构与硬件底座手记</h4>
              <p>梳理 CPU 流水线冒险、分支预测器、Cache 一致性协议与操作系统底层机制，构建自底向上的坚固工程认知。</p>
              <div class="card-foot">
                <span>Architecture · OS</span>
                <span class="card-action-arrow">↗</span>
              </div>
            </div>

            <!-- 卡片 3: EDA 与工具链 -->
            <div class="project-card">
              <div class="card-top-meta">
                <span class="card-topic-badge">TOOLCHAIN</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">DEV EXP</span>
              </div>
              <h4>EDA 工具链与数字仿真工作流</h4>
              <p>主流 EDA 软件环境配置、仿真自动化脚本（Makefile / Shell）、Linux 终端套件与协同最佳实践。</p>
              <div class="card-foot">
                <span>Gowin · Vivado · Linux</span>
                <span class="card-action-arrow">↗</span>
              </div>
            </div>

            <!-- 卡片 4: 通信与总线 -->
            <div class="project-card">
              <div class="card-top-meta">
                <span class="card-topic-badge">HARDWARE BUS</span>
                <span style="font-family: 'DM Mono', monospace; font-size: 11px; color: var(--ink-dim);">PROTOCOLS</span>
              </div>
              <h4>总线协议与物理层通信实践</h4>
              <p>从 SPI、I2C 串行通信到差分信号电平握手，深入解析时钟极性、相位配置与硬件消抖处理。</p>
              <div class="card-foot">
                <span>SPI · I2C · UART</span>
                <span class="card-action-arrow">↗</span>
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
          <a href="#chapter-01" class="toc-link level-3">Plate I: Zynq-7000 FIR (NEW)</a>
          <a href="#chapter-01" class="toc-link level-3">Plate II: GW1NR-9C LCD</a>
          <a href="#cards-grid-title" class="toc-link level-3">工程基底与专题演练</a>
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

      window.addEventListener("scroll", function() {
        var winScroll = document.documentElement.scrollTop || document.body.scrollTop;
        var height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        var scrolled = (winScroll / height) * 100;
        var bar = document.getElementById("reading-progress");
        if (bar) bar.style.width = scrolled + "%";

        var sections = [
          {id: "prologue", el: document.getElementById("prologue")},
          {id: "notice", el: document.getElementById("notice")},
          {id: "chapter-01", el: document.getElementById("chapter-01")},
          {id: "chapter-02", el: document.getElementById("chapter-02")},
          {id: "chapter-03", el: document.getElementById("chapter-03")}
        ];
        var scrollPos = winScroll + 140;
        var current = null;
        sections.forEach(function(s) {
          if (s.el && s.el.offsetTop <= scrollPos) {
            current = s.id;
          }
        });
        if (current) {
          document.querySelectorAll(".toc-link").forEach(function(a) {
            if (a.getAttribute("href") === "#" + current) {
              a.classList.add("active");
            } else {
              a.classList.remove("active");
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
</html>
"""

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(INDEX_HTML_CONTENT)
print("Updated index.html with 3-column categorized documentation layout successfully!")

# 2. Update articles/fpga-lcd-sd-card-image-display.html
with open(LCD_PATH, "r", encoding="utf-8") as f:
    lcd_content = f.read()

# Replace header/container with docs-layout and left sidebar if not already present
if 'class="docs-layout"' not in lcd_content:
    # Wrap with 3-column layout
    # Extract article-content inside
    m = re.search(r'<article class="article-content" id="article-content">([\s\S]*?)</article>', lcd_content)
    article_body = m.group(1) if m else ""

    LCD_HTML_NEW = f"""<!doctype html>
<html lang="zh-CN" data-theme="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="基于 GOWIN FPGA 的 LCD RGB 显示与 SD 卡图片读取实现记录。" />
    <title>FPGA实现LCD显示SD卡内的图片 | Khalil 硬件工程手记</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@500;600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="../assets/vendor/katex/katex.min.css" />
    <link rel="stylesheet" href="../styles.css?v=20261002.v2" />
  </head>
  <body>
    <!-- 顶部全宽阅读进度条 -->
    <div class="reading-progress-track" aria-hidden="true">
      <div class="reading-progress-bar" id="reading-progress"></div>
    </div>

    <!-- 顶部移动端导航条 -->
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

    <!-- 三栏文档知识库布局 -->
    <div class="docs-layout">
      <!-- 左栏：分类导航树 -->
      <aside class="docs-sidebar" id="docs-sidebar">
        <div class="sidebar-search">
          <span class="search-icon">🔍</span>
          <input type="text" id="sidebar-search-input" placeholder="搜索文档 (Ctrl K)" oninput="filterSidebarNav(this.value)" />
          <kbd>⌘K</kbd>
        </div>

        <div class="sidebar-section-badge">
          <span class="badge-dot"></span>
          <span>数字系统与 FPGA 实战</span>
        </div>

        <nav class="sidebar-nav" id="sidebar-nav-tree">
          <div class="nav-group">
            <div class="nav-group-title">写在前面</div>
            <a href="../index.html" class="nav-item">
              <span class="nav-icon">📖</span>
              <span class="nav-label">卷首语与站点导读</span>
            </a>
          </div>

          <div class="nav-group">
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
          </div>

          <div class="nav-group">
            <div class="nav-group-title">体系结构与总线</div>
            <a href="../index.html#projects" class="nav-item">
              <span class="nav-icon">🏛️</span>
              <span class="nav-label">计算机体系结构手记</span>
            </a>
            <a href="../index.html#projects" class="nav-item">
              <span class="nav-icon">🔌</span>
              <span class="nav-label">总线协议与物理层通信</span>
            </a>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">算法与工具链</div>
            <a href="../index.html#projects" class="nav-item">
              <span class="nav-icon">🧮</span>
              <span class="nav-label">算法演练与时空复杂度</span>
            </a>
            <a href="../index.html#projects" class="nav-item">
              <span class="nav-icon">🛠️</span>
              <span class="nav-label">EDA 工具链与仿真流</span>
            </a>
          </div>

          <div class="nav-group">
            <div class="nav-group-title">理论科普与札记</div>
            <a href="../index.html#about" class="nav-item">
              <span class="nav-icon">📜</span>
              <span class="nav-label">硬件工程哲学与底层认知</span>
            </a>
          </div>
        </nav>

        <div class="sidebar-footer">
          <button class="footer-theme-toggle" onclick="toggleTheme()">
            <span class="theme-icon">🌙</span>
            <span class="theme-label-text">深色模式 / 暖纸模式</span>
          </button>
          <a class="footer-link" href="https://github.com/polohu886" target="_blank">GitHub</a>
        </div>
      </aside>

      <!-- 中栏：文章正文区 -->
      <main class="docs-main" id="main-content">
        <div class="article-action-bar">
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
        </div>

        <article class="article-content">
          <header class="article-title-block">
            <div class="article-meta-row">
              <span class="meta-tag">FOLIO 2026.09.04</span>
              <span class="meta-sep">/</span>
              <span class="meta-tag">COURSE PROJECT / FPGA</span>
              <span class="meta-sep">/</span>
              <span class="meta-tag">8 MIN READ</span>
            </div>
            <h1 class="article-main-title">FPGA实现LCD显示SD卡内的图片</h1>
            <p class="article-abstract">
              基于 GOWIN 平台，从 RGB 显示时序、消隐区参数计算到 SDIO 物理层状态机设计，记录图片显示链路的设计与软硬件实现细节。
            </p>
          </header>

          <div class="callout-box warning">
            <div class="callout-header">
              <span class="callout-icon">⚠️</span>
              <span class="callout-title">工程实战说明</span>
            </div>
            <div class="callout-body">
              <p>本项目已在高云 GW1NR-9C 硬件平台通过逻辑分析仪与示波器验证，实现了 480×272 分辨率下的 24-bit 纯硬件零帧延迟流水线读取与显示。</p>
            </div>
          </div>

          <div class="article-body-html" id="rendered-content">
{article_body}
          </div>

          <footer class="article-footer-box">
            <div class="footer-sign">
              <span class="footer-mark">§</span>
              <span>2026 Khalil Engineering Monograph · Hangzhou, China · All Rights Reserved</span>
            </div>
          </footer>
        </article>
      </main>

      <!-- 右栏：本页内容 -->
      <aside class="docs-toc" id="docs-toc">
        <div class="toc-header">
          <span>本页内容</span>
        </div>
        <nav class="toc-nav" id="toc-nav-list">
          <a href="#rgb-timing" class="toc-link level-2">RGB 时序参数与消隐区</a>
          <a href="#sd-protocol" class="toc-link level-2">SD/SDIO 物理层协议</a>
          <a href="#verilog-modules" class="toc-link level-2">核心 Verilog 状态机模块</a>
        </nav>
        <div class="toc-footer">
          <a class="back-top-link" href="#main-content">回到顶部 ↑</a>
        </div>
      </aside>
    </div>

    <script src="../assets/vendor/katex/katex.min.js"></script>
    <script src="../assets/vendor/katex/auto-render.min.js"></script>
    <script>
      document.addEventListener("DOMContentLoaded", function() {{
        if (typeof renderMathInElement === "function") {{
          renderMathInElement(document.body, {{
            delimiters: [
              {{left: "$$", right: "$$", display: true}},
              {{left: "$", right: "$", display: false}}
            ],
            throwOnError: false
          }});
        }}
      }});

      function toggleTheme() {{
        var html = document.documentElement;
        var current = html.getAttribute("data-theme") || "dark";
        var next = current === "dark" ? "light" : "dark";
        html.setAttribute("data-theme", next);
        localStorage.setItem("khalil-theme", next);
        updateThemeIcons(next);
      }}

      function updateThemeIcons(theme) {{
        var icons = document.querySelectorAll(".theme-icon");
        icons.forEach(function(icon) {{
          icon.textContent = theme === "dark" ? "🌙" : "☀️";
        }});
      }}

      (function initTheme() {{
        var saved = localStorage.getItem("khalil-theme") || "dark";
        document.documentElement.setAttribute("data-theme", saved);
        updateThemeIcons(saved);
      }})();

      var sidebarToggle = document.getElementById("sidebar-toggle");
      var sidebar = document.getElementById("docs-sidebar");
      if (sidebarToggle && sidebar) {{
        sidebarToggle.addEventListener("click", function() {{
          sidebar.classList.toggle("open");
        }});
      }}

      window.addEventListener("scroll", function() {{
        var winScroll = document.documentElement.scrollTop || document.body.scrollTop;
        var height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        var scrolled = (winScroll / height) * 100;
        var bar = document.getElementById("reading-progress");
        if (bar) bar.style.width = scrolled + "%";
      }});

      function filterSidebarNav(query) {{
        var q = query.trim().toLowerCase();
        var items = document.querySelectorAll("#sidebar-nav-tree .nav-item");
        items.forEach(function(item) {{
          var text = item.textContent.toLowerCase();
          if (!q || text.indexOf(q) !== -1) {{
            item.style.display = "flex";
          }} else {{
            item.style.display = "none";
          }}
        }});
      }}
    </script>
  </body>
</html>
"""
    with open(LCD_PATH, "w", encoding="utf-8") as f:
        f.write(LCD_HTML_NEW)
    print("Updated articles/fpga-lcd-sd-card-image-display.html with docs layout successfully!")
"""

with open(r"E:\myweb\khalil-blog\scripts\update_all_pages.py", "w", encoding="utf-8") as f:
    f.write(INDEX_HTML_CONTENT)

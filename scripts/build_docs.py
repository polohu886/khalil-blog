# -*- coding: utf-8 -*-
"""
scripts/build_docs.py
Complete compiler for Khalil Engineering Documentation:
- Compiles 'E:\\Desktop\\fpga实现任意滤波器基于zynq.md' into 'articles/fpga-zynq-fir-filter.html'
- Applies 3-column / 2-column documentation layout matching the user's reference image:
  * Left Sidebar: Categorized Navigation Tree (分类) with active indicator
  * Middle Reader: Action Bar (Copy Markdown, Export PDF), Title, Callouts, Formulas, Figures, Code Blocks
  * Right Sidebar: '本页内容' (TOC) with dynamic scrollspy
"""

import os
import re
import html

from pathlib import Path

WORKSPACE_DIR = str(Path(__file__).resolve().parent.parent)
SOURCE_MD = os.path.join(WORKSPACE_DIR, "posts", "fpga-zynq-fir-filter.md")
TARGET_HTML = os.path.join(WORKSPACE_DIR, "articles", "fpga-zynq-fir-filter.html")

def inline_format(text):
    # Inline code
    text = re.sub(r'`([^`]+)`', r'<code>\1</code>', text)
    # Bold
    text = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', text)
    # Italic
    text = re.sub(r'\*([^*]+)\*', r'<em>\1</em>', text)
    # Links [text](url)
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', r'<a href="\2">\1</a>', text)
    return text

def parse_markdown(md_text):
    lines = md_text.splitlines()
    html_out = []
    toc_items = []
    
    in_code_block = False
    code_lang = ""
    code_lines = []
    
    in_table = False
    table_lines = []
    
    in_list = False
    list_type = None # 'ul' or 'ol'
    
    in_blockquote = False
    quote_lines = []

    h2_counter = 0
    h3_counter = 0

    def flush_list():
        nonlocal in_list, list_type
        if in_list:
            html_out.append(f"</{list_type}>")
            in_list = False
            list_type = None

    def flush_quote():
        nonlocal in_blockquote, quote_lines
        if in_blockquote:
            quote_content = "<br />".join([inline_format(l) for l in quote_lines])
            html_out.append(f'<blockquote class="doc-quote">{quote_content}</blockquote>')
            in_blockquote = False
            quote_lines = []

    def flush_table():
        nonlocal in_table, table_lines
        if in_table and table_lines:
            header_line = table_lines[0]
            header_cols = [c.strip() for c in header_line.strip('|').split('|')]
            
            body_rows = []
            for row_line in table_lines[2:]:
                if not row_line.strip():
                    continue
                cols = [c.strip() for c in row_line.strip('|').split('|')]
                body_rows.append(cols)
            
            table_html = ['<div class="table-wrapper"><table class="doc-table"><thead><tr>']
            for hc in header_cols:
                table_html.append(f'<th>{inline_format(hc)}</th>')
            table_html.append('</tr></thead><tbody>')
            for row in body_rows:
                table_html.append('<tr>')
                for c in row:
                    table_html.append(f'<td>{inline_format(c)}</td>')
                table_html.append('</tr>')
            table_html.append('</tbody></table></div>')
            html_out.append("".join(table_html))
            in_table = False
            table_lines = []

    i = 0
    n = len(lines)
    
    while i < n:
        line = lines[i]
        stripped = line.strip()

        # Handle Code Block boundary
        if stripped.startswith("```"):
            flush_list()
            flush_quote()
            flush_table()
            if in_code_block:
                # End of code block
                raw_code = "\n".join(code_lines)
                escaped_code = html.escape(raw_code)
                display_lang = code_lang if code_lang else "TEXT"
                html_out.append(f'''
<div class="code-block-wrapper">
  <div class="code-block-header">
    <span class="code-lang-tag">{display_lang.upper()}</span>
    <button class="code-copy-btn" onclick="copyCodeBlock(this)">复制</button>
  </div>
  <pre><code class="language-{display_lang}">{escaped_code}</code></pre>
</div>''')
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

        # Handle Blockquote
        if stripped.startswith(">"):
            flush_list()
            flush_table()
            in_blockquote = True
            quote_lines.append(stripped[1:].strip())
            i += 1
            continue
        elif in_blockquote:
            flush_quote()

        # Handle Table
        if "|" in stripped and stripped.startswith("|") and stripped.endswith("|"):
            flush_list()
            flush_quote()
            in_table = True
            table_lines.append(stripped)
            i += 1
            continue
        elif in_table:
            flush_table()

        # Blank line
        if not stripped:
            flush_list()
            flush_quote()
            flush_table()
            i += 1
            continue

        # Horizontal rule
        if stripped in ("---", "----", "***"):
            flush_list()
            flush_quote()
            flush_table()
            html_out.append('<hr class="doc-divider" />')
            i += 1
            continue

        # Headings
        if stripped.startswith("#"):
            flush_list()
            flush_quote()
            flush_table()
            
            level = len(stripped.split()[0])
            heading_text = stripped[level:].strip()

            # Skip the first document H1 as it is rendered in article header
            if level == 1:
                i += 1
                continue

            # Skip the markdown's own static TOC section ("## 目录")
            if level == 2 and "目录" in heading_text:
                i += 1
                while i < n and not lines[i].strip().startswith("##") and lines[i].strip() != "---":
                    i += 1
                if i < n and lines[i].strip() == "---":
                    i += 1
                continue

            # Generate anchor id
            if level == 2:
                h2_counter += 1
                h3_counter = 0
                slug = f"sec-{h2_counter}"
                clean_title = re.sub(r'^[一二三四五六七八九十]+[、\s]*', '', heading_text)
                toc_items.append({"level": 2, "id": slug, "title": clean_title, "full": heading_text})
                html_out.append(f'<h2 id="{slug}" class="doc-h2">{inline_format(heading_text)}</h2>')
            elif level == 3:
                h3_counter += 1
                slug = f"sec-{h2_counter}-{h3_counter}"
                # Check if it's a pitfall callout: 【踩坑 X】
                if "【踩坑" in heading_text:
                    toc_items.append({"level": 3, "id": slug, "title": heading_text, "full": heading_text})
                    callout_html = [f'''
<div id="{slug}" class="callout-box warning">
  <div class="callout-header">
    <span class="callout-icon">⚠️</span>
    <span class="callout-title">{inline_format(heading_text)}</span>
  </div>
  <div class="callout-body">
''']
                    i += 1
                    # Collect content of the pitfall
                    while i < n and not lines[i].strip().startswith("#") and lines[i].strip() != "---":
                        if lines[i].strip():
                            callout_html.append(f'<p>{inline_format(lines[i].strip())}</p>')
                        i += 1
                    callout_html.append('</div></div>')
                    html_out.append("".join(callout_html))
                    continue
                else:
                    clean_h3 = re.sub(r'^\d+\.\d+\s*', '', heading_text)
                    toc_items.append({"level": 3, "id": slug, "title": clean_h3, "full": heading_text})
                    html_out.append(f'<h3 id="{slug}" class="doc-h3">{inline_format(heading_text)}</h3>')
            elif level == 4:
                slug = f"h4-{h2_counter}-{h3_counter}-{i}"
                if "💡" in heading_text or "选型" in heading_text or "解析" in heading_text:
                    html_out.append(f'''
<div class="callout-box tip">
  <div class="callout-header">
    <span class="callout-icon">💡</span>
    <span class="callout-title">{inline_format(heading_text)}</span>
  </div>
</div>''')
                else:
                    html_out.append(f'<h4 id="{slug}" class="doc-h4">{inline_format(heading_text)}</h4>')
            i += 1
            continue

        # Images
        img_match = re.match(r'!\[(.*?)\]\((.*?)\)', stripped)
        if img_match:
            flush_list()
            flush_quote()
            flush_table()
            alt = img_match.group(1)
            src = img_match.group(2)
            # Localize Typora image path
            if "typora-user-images" in src:
                filename = os.path.basename(src)
                src = f"../assets/images/zynq-fir/{filename}"
            html_out.append(f'''
<figure class="doc-figure">
  <img src="{src}" alt="{alt}" loading="lazy" />
  {f'<figcaption>{alt}</figcaption>' if alt else ''}
</figure>''')
            i += 1
            continue

        # Unordered list
        if stripped.startswith("- ") or stripped.startswith("* "):
            flush_quote()
            flush_table()
            if not in_list or list_type != 'ul':
                flush_list()
                html_out.append('<ul class="doc-list">')
                in_list = True
                list_type = 'ul'
            item_text = stripped[2:].strip()
            html_out.append(f'<li>{inline_format(item_text)}</li>')
            i += 1
            continue

        # Ordered list
        ord_match = re.match(r'^(\d+)\.\s+(.*)$', stripped)
        if ord_match:
            flush_quote()
            flush_table()
            if not in_list or list_type != 'ol':
                flush_list()
                html_out.append('<ol class="doc-list">')
                in_list = True
                list_type = 'ol'
            item_text = ord_match.group(2).strip()
            html_out.append(f'<li>{inline_format(item_text)}</li>')
            i += 1
            continue

        # Regular paragraph
        flush_list()
        flush_quote()
        flush_table()
        html_out.append(f'<p>{inline_format(stripped)}</p>')
        i += 1

    flush_list()
    flush_quote()
    flush_table()
    
    return "\n".join(html_out), toc_items


def build_full_html():
    with open(SOURCE_MD, "r", encoding="utf-8") as f:
        raw_md = f.read()

    body_html, toc_items = parse_markdown(raw_md)

    # Build TOC navigation HTML
    toc_html = []
    for item in toc_items:
        cls = "toc-link level-2" if item["level"] == 2 else "toc-link level-3"
        toc_html.append(f'<a href="#{item["id"]}" class="{cls}">{item["title"]}</a>')
    toc_str = "\n".join(toc_html)

    # Escape raw markdown for client-side copy
    escaped_raw_md = html.escape(raw_md)

    page_html = f'''<!doctype html>
<html lang="zh-CN" data-theme="dark">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <meta name="description" content="基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现，涵盖 50 MSPS 实时采样、400 阶偶对称滤波与软硬件协同设计。" />
    <title>Zynq-7000 动态任意 FIR 滤波器设计与实现 | Khalil 硬件工程手记</title>
    <link rel="preconnect" href="https://fonts.googleapis.com" />
    <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin />
    <link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500;600&family=Noto+Serif+SC:wght@500;600;700;900&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap" rel="stylesheet" />
    <link rel="stylesheet" href="../assets/vendor/katex/katex.min.css" />
    <link rel="stylesheet" href="../styles.css?v=20261002.v2" />
  </head>
  <body>
    <!-- 顶部全宽阅读进度条 -->
    <div class="reading-progress-track" aria-hidden="true">
      <div class="reading-progress-bar" id="reading-progress"></div>
    </div>

    <!-- 顶部移动端/紧凑导航条 -->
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

    <!-- 主体三栏/双栏文档布局容器 -->
    <div class="docs-layout">
      <!-- =================================================================
           左栏：分类导航树 (Categories Sidebar)
           ================================================================= -->
      <aside class="docs-sidebar" id="docs-sidebar">
        <!-- 侧边栏搜索框 -->
        <div class="sidebar-search">
          <span class="search-icon">🔍</span>
          <input type="text" id="sidebar-search-input" placeholder="搜索文档 (Ctrl K)" oninput="filterSidebarNav(this.value)" />
          <kbd>⌘K</kbd>
        </div>

        <!-- 当前专栏提示 -->
        <div class="sidebar-section-badge">
          <span class="badge-dot"></span>
          <span>数字系统与 FPGA 实战</span>
        </div>

        <!-- 分类目录树 -->
        <nav class="sidebar-nav" id="sidebar-nav-tree">
          <!-- 分类 0: 卷首 -->
          <div class="nav-group">
            <div class="nav-group-title">写在前面</div>
            <a href="../index.html" class="nav-item">
              <span class="nav-icon">📖</span>
              <span class="nav-label">卷首语与站点导读</span>
            </a>
          </div>

          <!-- 分类 1: FPGA 与数字信号处理 (当前激活组) -->
          <div class="nav-group">
            <div class="nav-group-title">FPGA 与硬件工程</div>
            <a href="fpga-lcd-sd-card-image-display.html" class="nav-item">
              <span class="nav-icon">⚡</span>
              <span class="nav-label">GOWIN LCD 显示 SD 卡图片</span>
            </a>
            <a href="fpga-zynq-fir-filter.html" class="nav-item active">
              <span class="nav-icon">🔬</span>
              <span class="nav-label">Zynq-7000 动态任意 FIR 滤波器</span>
              <span class="nav-pill-badge">NEW</span>
            </a>
          </div>

          <!-- 分类 2: 体系结构与总线 -->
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

          <!-- 分类 3: 算法与工具链 -->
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

          <!-- 分类 4: 卷末札记 -->
          <div class="nav-group">
            <div class="nav-group-title">理论科普与札记</div>
            <a href="../index.html#about" class="nav-item">
              <span class="nav-icon">📜</span>
              <span class="nav-label">硬件工程哲学与底层认知</span>
            </a>
          </div>
        </nav>

        <!-- 侧边栏底部工具栏 -->
        <div class="sidebar-footer">
          <button class="footer-theme-toggle" onclick="toggleTheme()">
            <span class="theme-icon">🌙</span>
            <span class="theme-label-text">深色模式 / 暖纸模式</span>
          </button>
          <a class="footer-link" href="https://github.com/polohu886" target="_blank">GitHub</a>
        </div>
      </aside>

      <!-- =================================================================
           中栏：文章阅读主区 (Main Content)
           ================================================================= -->
      <main class="docs-main" id="main-content">
        <!-- 顶部操作条 (Action Bar) -->
        <div class="article-action-bar">
          <div class="action-left">
            <button class="doc-btn" onclick="copyMarkdownDoc()">
              <span class="btn-icon">📋</span>
              <span>Copy Markdown</span>
            </button>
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

        <!-- 文章头部元数据 -->
        <article class="article-content">
          <header class="article-title-block">
            <div class="article-meta-row">
              <span class="meta-tag">FOLIO 2026.10</span>
              <span class="meta-sep">/</span>
              <span class="meta-tag">HARDWARE MONOGRAPH</span>
              <span class="meta-sep">/</span>
              <span class="meta-tag">XC7Z020 + ADA107</span>
            </div>
            <h1 class="article-main-title">基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现</h1>
            <p class="article-abstract">
              本篇工程典籍详尽记录从 PC 端 Python 窗口法算法建模、自适应 0 dB 增益峰值校正，到 ARM PS 端四段式单拍握手、FPGA PL 端 FIR Compiler 7.2 400 阶硬件流水线及双相时钟架构的完整实战闭环。
            </p>
          </header>

          <!-- 警告提示盒：情况说明 (Matching reference image) -->
          <div class="callout-box warning">
            <div class="callout-header">
              <span class="callout-icon">⚠️</span>
              <span class="callout-title">工程背景与情况说明</span>
            </div>
            <div class="callout-body">
              <p>本项目已完成全链路硬件验证（Z7-Lite 开发板 + ADA107 高速子卡 + 示波器）。系统支持低通、高通、带通、带阻等任意类型滤波器的毫秒级动态在线重载，通带峰值增益严格稳定在 1.0 (0 dB)，无削顶失真，无额外衰减。</p>
            </div>
          </div>

          <!-- 解析出的核心正文 HTML -->
          <div class="article-body-html" id="rendered-content">
{body_html}
          </div>

          <!-- 尾部著作权与版本说明 -->
          <footer class="article-footer-box">
            <div class="footer-sign">
              <span class="footer-mark">§</span>
              <span>2026 Khalil Engineering Monograph · Hangzhou, China · All Rights Reserved</span>
            </div>
          </footer>
        </article>
      </main>

      <!-- =================================================================
           右栏：本页内容 (Table of Contents)
           ================================================================= -->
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

    <!-- 离线 Markdown 原始全文存储 (供一键复制按钮读取) -->
    <script type="text/plain" id="raw-markdown-content">{escaped_raw_md}</script>

    <!-- KaTeX 本地运行脚本 -->
    <script src="../assets/vendor/katex/katex.min.js"></script>
    <script src="../assets/vendor/katex/auto-render.min.js"></script>

    <!-- 交互行为脚本 -->
    <script>
      // 1. 本地 KaTeX 渲染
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

      // 2. 复制 Markdown 全文
      function copyMarkdownDoc() {{
        var rawText = document.getElementById("raw-markdown-content").textContent;
        navigator.clipboard.writeText(rawText).then(function() {{
          alert("✓ Markdown 全文已成功复制到剪贴板！");
        }}).catch(function(err) {{
          console.error("复制失败:", err);
        }});
      }}

      // 3. 单个代码块复制
      function copyCodeBlock(btn) {{
        var pre = btn.closest(".code-block-wrapper").querySelector("pre code");
        if (pre) {{
          navigator.clipboard.writeText(pre.innerText).then(function() {{
            var orig = btn.innerText;
            btn.innerText = "已复制 ✓";
            btn.style.borderColor = "var(--terracotta)";
            setTimeout(function() {{
              btn.innerText = orig;
              btn.style.borderColor = "";
            }}, 2000);
          }});
        }}
      }}

      // 4. 明暗主题切换 (支持保存到 localStorage)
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

      // 5. 移动端抽屉开关
      var sidebarToggle = document.getElementById("sidebar-toggle");
      var sidebar = document.getElementById("docs-sidebar");
      if (sidebarToggle && sidebar) {{
        sidebarToggle.addEventListener("click", function() {{
          sidebar.classList.toggle("open");
        }});
      }}

      // 6. 滚动进度指示与 TOC 高亮 (ScrollSpy)
      window.addEventListener("scroll", function() {{
        var winScroll = document.documentElement.scrollTop || document.body.scrollTop;
        var height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
        var scrolled = (winScroll / height) * 100;
        var bar = document.getElementById("reading-progress");
        if (bar) bar.style.width = scrolled + "%";

        // ScrollSpy TOC
        var headers = document.querySelectorAll(".doc-h2, .doc-h3");
        var scrollPos = winScroll + 120;
        var currentActive = null;
        headers.forEach(function(h) {{
          if (h.offsetTop <= scrollPos) {{
            currentActive = h.id;
          }}
        }});
        if (currentActive) {{
          var tocLinks = document.querySelectorAll(".toc-link");
          tocLinks.forEach(function(a) {{
            if (a.getAttribute("href") === "#" + currentActive) {{
              a.classList.add("active");
            }} else {{
              a.classList.remove("active");
            }}
          }});
        }}
      }});

      // 7. 侧边栏实时过滤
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
'''

    with open(TARGET_HTML, "w", encoding="utf-8") as f:
        f.write(page_html)

    print(f"Generated {TARGET_HTML} successfully! Size: {os.path.getsize(TARGET_HTML)} bytes")

if __name__ == "__main__":
    build_full_html()

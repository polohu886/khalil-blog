# -*- coding: utf-8 -*-
"""
scripts/repair_layouts.py
Fixes:
1. Unclosed <nav> and <aside> tags in fpga-zynq-fir-filter.html and fpga-lcd-sd-card-image-display.html
   which caused the main content to be rendered BELOW the sidebar!
2. Ensures class="nav-item active" is on the correct link in each page so the black pill background is visible.
3. Ensures styles.css has rock-solid .nav-item.active rules with black pill in light mode and cream pill in dark mode.
4. Validates all HTML files with TagChecker to guarantee 0 mismatched/unclosed tags.
"""

import os
import re
from html.parser import HTMLParser

WORKSPACE_DIR = r"E:\myweb\khalil-blog"
INDEX_PATH = os.path.join(WORKSPACE_DIR, "index.html")
LCD_HTML_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-lcd-sd-card-image-display.html")
ZYNQ_HTML_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-zynq-fir-filter.html")
CSS_PATH = os.path.join(WORKSPACE_DIR, "styles.css")

# =========================================================================
# Step 1: Update styles.css with rock-solid .nav-item.active styling
# =========================================================================
with open(CSS_PATH, "r", encoding="utf-8") as f:
    css_text = f.read()

# Add root defaults for active pill
if "--active-pill-bg:" not in css_text[:1500]:
    css_text = css_text.replace(
        "--card-bg: #ffffff;",
        "--card-bg: #ffffff;\n  --active-pill-bg: #1f1e1d;\n  --active-pill-text: #ffffff;"
    )

# Ensure strong .nav-item.active styles
active_style = """
/* Active Navigation Pill (Black background in light mode, cream in dark mode) */
.nav-item.active {
  background-color: var(--active-pill-bg) !important;
  color: var(--active-pill-text) !important;
  font-weight: 600 !important;
  border-radius: var(--radius-sm);
}

.nav-item.active .nav-label {
  color: var(--active-pill-text) !important;
  font-weight: 600 !important;
}

.nav-item.active .nav-icon {
  color: var(--active-pill-text) !important;
}

.nav-item.active .nav-pill-badge {
  background-color: var(--terracotta) !important;
  color: #ffffff !important;
}

.nav-item.active .nav-pill-badge.badge-outline {
  border-color: rgba(255, 255, 255, 0.4) !important;
  color: rgba(255, 255, 255, 0.9) !important;
}
"""

if "/* Active Navigation Pill" not in css_text:
    css_text += "\n" + active_style

with open(CSS_PATH, "w", encoding="utf-8") as f:
    f.write(css_text)
print("Updated styles.css with guaranteed active pill styles.")

# =========================================================================
# Step 2: Define the exact, valid sidebar HTML for each page
# =========================================================================
def generate_sidebar_html(active_page="index", prefix=""):
    """
    prefix: '' for index.html, '../' for articles/*.html
    active_page: 'index', 'zynq', or 'gowin'
    """
    home_href = f"{prefix}index.html"
    zynq_href = f"{prefix}articles/fpga-zynq-fir-filter.html" if prefix == "" else "fpga-zynq-fir-filter.html"
    gowin_href = f"{prefix}articles/fpga-lcd-sd-card-image-display.html" if prefix == "" else "fpga-lcd-sd-card-image-display.html"
    
    arch_href = f"{prefix}index.html#card-arch" if prefix != "" else "#card-arch"
    bus_href = f"{prefix}index.html#card-bus" if prefix != "" else "#card-bus"
    algo_href = f"{prefix}index.html#card-algo" if prefix != "" else "#card-algo"
    eda_href = f"{prefix}index.html#card-eda" if prefix != "" else "#card-eda"
    about_href = f"{prefix}index.html#about" if prefix != "" else "#about"

    act_index = ' active' if active_page == 'index' else ''
    act_zynq = ' active' if active_page == 'zynq' else ''
    act_gowin = ' active' if active_page == 'gowin' else ''

    return f"""      <!-- =================================================================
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
            <a href="{home_href}" class="nav-item{act_index}" data-nav="prologue">
              <span class="nav-icon">📖</span>
              <span class="nav-label">写在前面 / 站点导读</span>
            </a>
          </div>

          <!-- 分类 1: FPGA 与数字信号处理 (完整长文) -->
          <div class="nav-group">
            <div class="nav-group-title">FPGA 与硬件工程</div>
            <a href="{zynq_href}" class="nav-item{act_zynq}" data-nav="zynq">
              <span class="nav-icon">🔬</span>
              <span class="nav-label">Zynq-7000 动态任意 FIR 滤波器</span>
              <span class="nav-pill-badge">NEW</span>
            </a>
            <a href="{gowin_href}" class="nav-item{act_gowin}" data-nav="gowin">
              <span class="nav-icon">⚡</span>
              <span class="nav-label">GOWIN LCD 显示 SD 卡图片</span>
              <span class="nav-pill-badge badge-outline">全文</span>
            </a>
          </div>

          <!-- 分类 2: 体系结构与总线 (专题卡片) -->
          <div class="nav-group">
            <div class="nav-group-title">体系结构与总线</div>
            <a href="{arch_href}" class="nav-item" data-nav="card-arch">
              <span class="nav-icon">🏛️</span>
              <span class="nav-label">计算机体系结构手记</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
            <a href="{bus_href}" class="nav-item" data-nav="card-bus">
              <span class="nav-icon">🔌</span>
              <span class="nav-label">总线协议与物理层通信</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
          </div>

          <!-- 分类 3: 算法与工具链 (专题卡片) -->
          <div class="nav-group">
            <div class="nav-group-title">算法与工具链</div>
            <a href="{algo_href}" class="nav-item" data-nav="card-algo">
              <span class="nav-icon">🧮</span>
              <span class="nav-label">算法演练与时空复杂度</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
            <a href="{eda_href}" class="nav-item" data-nav="card-eda">
              <span class="nav-icon">🛠️</span>
              <span class="nav-label">EDA 工具链与仿真流</span>
              <span class="nav-pill-badge badge-outline">卡片</span>
            </a>
          </div>

          <!-- 分类 4: 卷末札记 -->
          <div class="nav-group">
            <div class="nav-group-title">理论科普与札记</div>
            <a href="{about_href}" class="nav-item" data-nav="about">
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
      </aside>"""

# =========================================================================
# Step 3: Repair fpga-zynq-fir-filter.html
# =========================================================================
with open(ZYNQ_HTML_PATH, "r", encoding="utf-8") as f:
    zynq_content = f.read()

# Replace the entire <aside class="docs-sidebar"...</aside> block cleanly
sidebar_zynq = generate_sidebar_html(active_page="zynq", prefix="../")
zynq_content = re.sub(
    r'<!--\s*=*左栏：[\s\S]*?<\/aside>',
    sidebar_zynq,
    zynq_content
)
# If the comment wasn't there, replace from <aside to </aside>
if '<aside class="docs-sidebar"' in zynq_content and sidebar_zynq not in zynq_content:
    zynq_content = re.sub(
        r'<aside class="docs-sidebar"[\s\S]*?<\/aside>',
        sidebar_zynq,
        zynq_content
    )

with open(ZYNQ_HTML_PATH, "w", encoding="utf-8") as f:
    f.write(zynq_content)
print("Repaired fpga-zynq-fir-filter.html sidebar.")

# =========================================================================
# Step 4: Repair fpga-lcd-sd-card-image-display.html
# =========================================================================
with open(LCD_HTML_PATH, "r", encoding="utf-8") as f:
    lcd_content = f.read()

sidebar_lcd = generate_sidebar_html(active_page="gowin", prefix="../")
lcd_content = re.sub(
    r'<aside class="docs-sidebar"[\s\S]*?<\/aside>',
    sidebar_lcd,
    lcd_content
)

with open(LCD_HTML_PATH, "w", encoding="utf-8") as f:
    f.write(lcd_content)
print("Repaired fpga-lcd-sd-card-image-display.html sidebar.")

# =========================================================================
# Step 5: Repair index.html
# =========================================================================
with open(INDEX_PATH, "r", encoding="utf-8") as f:
    index_content = f.read()

sidebar_index = generate_sidebar_html(active_page="index", prefix="")
index_content = re.sub(
    r'<aside class="docs-sidebar"[\s\S]*?<\/aside>',
    sidebar_index,
    index_content
)

with open(INDEX_PATH, "w", encoding="utf-8") as f:
    f.write(index_content)
print("Repaired index.html sidebar.")

# =========================================================================
# Step 6: Validate ALL HTML files with TagChecker
# =========================================================================
class StrictTagChecker(HTMLParser):
    def __init__(self, filename):
        super().__init__()
        self.filename = filename
        self.stack = []
        self.void_tags = {'meta', 'link', 'img', 'br', 'hr', 'input', 'kbd', 'col', 'source'}
        self.errors = []
    def handle_starttag(self, tag, attrs):
        if tag not in self.void_tags:
            self.stack.append((tag, self.getpos()))
    def handle_endtag(self, tag):
        if tag in self.void_tags:
            return
        if self.stack and self.stack[-1][0] == tag:
            self.stack.pop()
        else:
            self.errors.append(f'[{self.filename}] Mismatched end tag: </{tag}> at {self.getpos()}, expected </{self.stack[-1][0] if self.stack else "NONE"}>')

for path, name in [
    (INDEX_PATH, "index.html"),
    (ZYNQ_HTML_PATH, "fpga-zynq-fir-filter.html"),
    (LCD_HTML_PATH, "fpga-lcd-sd-card-image-display.html")
]:
    checker = StrictTagChecker(name)
    with open(path, "r", encoding="utf-8") as f:
        checker.feed(f.read())
    if checker.errors or checker.stack:
        print(f"❌ ERRORS in {name}:")
        for err in checker.errors:
            print("  ", err)
        for unclosed in checker.stack:
            print("   Unclosed tag:", unclosed)
    else:
        print(f"✅ {name}: 100% PERFECT HTML STRUCTURE! (0 errors, 0 unclosed tags)")


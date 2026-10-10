# -*- coding: utf-8 -*-
"""
scripts/update_styles.py
Enhances styles.css with:
- Dual-theme tokens (Claude Light & Vanguard Dark)
- 3-column / 2-column documentation layout
- Categorized navigation sidebar styling
- Action bar & Callout box styling
- Enhanced code blocks & responsive drawer
"""

import os

CSS_FILE = r"E:\myweb\khalil-blog\styles.css"

DOCS_CSS_ADDITIONS = """

/* ==========================================================================
   Documentation Knowledge Base Layout & Dual Theme System (Vanguard / Claude)
   Matching User Reference Image (万工笔记): Left Categories + Main + Right TOC
   ========================================================================== */

/* Dark Mode Tokens (Default in html[data-theme="dark"]) */
html[data-theme="dark"] {
  --canvas-bg: #121212;
  --card-bg: #1a1a1a;
  --card-subtle: #222222;
  --card-hover: #222222;
  
  --line-card: #2c2c2c;
  --line-subtle: #242424;
  --line-hover: #3d3d3d;
  
  --ink-black: #f6ede4;
  --ink-body: #cfc8bf;
  --ink-muted: #8e8880;
  --ink-dim: #6e6962;
  
  --terracotta: #d97706;
  --terracotta-hover: #b45309;
  --terracotta-wash: rgba(217, 119, 6, 0.12);
  --terracotta-border: rgba(217, 119, 6, 0.35);

  --sidebar-bg: #161616;
  --sidebar-border: #262626;
  --sidebar-item-hover: rgba(255, 255, 255, 0.04);
  
  --active-pill-bg: #f6ede4;
  --active-pill-text: #141414;
  
  --callout-bg: #221611;
  --callout-border: #cc5a36;
  --callout-text: #f3dfd5;
  
  --code-bg: #0d0d0d;
  --code-border: #262626;

  --shadow-card: 0 1px 3px rgba(0, 0, 0, 0.4), 0 4px 14px rgba(0, 0, 0, 0.3);
  --shadow-card-hover: 0 6px 20px rgba(0, 0, 0, 0.5), 0 0 0 1px var(--terracotta-border);
}

/* Light Mode Tokens Override */
html[data-theme="light"] {
  --canvas-bg: #f4efe6;
  --card-bg: #ffffff;
  --card-subtle: #fbf9f5;
  --card-hover: #ffffff;
  
  --line-card: #e2dacd;
  --line-subtle: #eee8de;
  --line-hover: #d4c7b5;
  
  --ink-black: #1f1e1d;
  --ink-body: #3d3935;
  --ink-muted: #706b65;
  --ink-dim: #969088;
  
  --terracotta: #cc5a36;
  --terracotta-hover: #b84b28;
  --terracotta-wash: #f7eeea;
  --terracotta-border: #ebd5cc;

  --sidebar-bg: #ece6dc;
  --sidebar-border: #ded5c7;
  --sidebar-item-hover: rgba(31, 30, 29, 0.05);

  --active-pill-bg: #1f1e1d;
  --active-pill-text: #ffffff;

  --callout-bg: #fdf5f0;
  --callout-border: #cc5a36;
  --callout-text: #3d3935;

  --code-bg: #181716;
  --code-border: #33312e;

  --shadow-card: 0 1px 3px rgba(35, 33, 31, 0.04), 0 4px 12px -2px rgba(35, 33, 31, 0.03);
  --shadow-card-hover: 0 8px 24px -4px rgba(35, 33, 31, 0.08), 0 0 0 1px var(--terracotta-border);
}

/* 1. 全局阅读进度条 */
.reading-progress-track {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 2px;
  background: transparent;
  z-index: 1000;
}

.reading-progress-bar {
  height: 100%;
  width: 0%;
  background: var(--terracotta);
  transition: width 0.08s linear;
}

/* 2. 顶部紧凑栏 (移动端为主) */
.docs-topbar {
  display: none;
  align-items: center;
  justify-content: space-between;
  padding: 12px 20px;
  background: var(--sidebar-bg);
  border-bottom: 1px solid var(--sidebar-border);
  position: sticky;
  top: 0;
  z-index: 900;
}

.topbar-left, .topbar-right {
  display: flex;
  align-items: center;
  gap: 12px;
}

.sidebar-toggle-btn {
  background: transparent;
  border: 1px solid var(--sidebar-border);
  color: var(--ink-black);
  padding: 6px 10px;
  border-radius: var(--radius-xs);
  cursor: pointer;
  font-size: 16px;
}

.brand-link {
  display: flex;
  align-items: baseline;
  gap: 6px;
}

.brand-title {
  font-family: "Noto Serif SC", serif;
  font-size: 18px;
  font-weight: 700;
  color: var(--ink-black);
}

.brand-sub {
  font-size: 12px;
  color: var(--terracotta);
  font-family: "DM Mono", monospace;
}

.theme-switch-btn {
  background: transparent;
  border: 1px solid var(--sidebar-border);
  border-radius: var(--radius-xs);
  padding: 5px 8px;
  cursor: pointer;
  font-size: 14px;
}

.github-btn {
  font-family: "DM Mono", monospace;
  font-size: 12px;
  color: var(--ink-body);
  border: 1px solid var(--sidebar-border);
  padding: 5px 10px;
  border-radius: var(--radius-xs);
}

/* 3. 三栏/双栏文档知识库网格布局 */
.docs-layout {
  display: flex;
  min-height: 100vh;
  width: 100%;
}

/* 4. 左侧分类导航栏 (Sidebar) */
.docs-sidebar {
  width: 270px;
  min-width: 270px;
  max-width: 270px;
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
}

.sidebar-search {
  position: relative;
  display: flex;
  align-items: center;
  background: var(--card-bg);
  border: 1px solid var(--sidebar-border);
  border-radius: var(--radius-sm);
  padding: 6px 12px;
  margin-bottom: 20px;
  gap: 8px;
}

.sidebar-search .search-icon {
  font-size: 12px;
  color: var(--ink-dim);
}

.sidebar-search input {
  background: transparent;
  border: none;
  outline: none;
  font-size: 12.5px;
  color: var(--ink-black);
  width: 100%;
  font-family: inherit;
}

.sidebar-search kbd {
  font-family: "DM Mono", monospace;
  font-size: 10px;
  background: var(--canvas-bg);
  border: 1px solid var(--sidebar-border);
  padding: 2px 5px;
  border-radius: 3px;
  color: var(--ink-dim);
}

.sidebar-section-badge {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: "DM Mono", monospace;
  font-size: 11px;
  font-weight: 600;
  color: var(--ink-dim);
  text-transform: uppercase;
  margin-bottom: 20px;
  padding: 4px 8px;
  background: var(--sidebar-item-hover);
  border-radius: var(--radius-xs);
}

.badge-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--terracotta);
}

.sidebar-nav {
  flex-grow: 1;
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.nav-group-title {
  font-family: "Noto Serif SC", serif;
  font-size: 12px;
  font-weight: 700;
  color: var(--ink-muted);
  letter-spacing: 0.05em;
  margin-bottom: 8px;
  padding-left: 6px;
  text-transform: uppercase;
}

.nav-item {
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
}

.nav-pill-badge {
  font-family: "DM Mono", monospace;
  font-size: 9px;
  padding: 1px 6px;
  border-radius: var(--radius-pill);
  background: var(--terracotta);
  color: #ffffff;
  font-weight: 700;
}

.sidebar-footer {
  margin-top: auto;
  padding-top: 16px;
  border-top: 1px solid var(--sidebar-border);
  display: flex;
  align-items: center;
  justify-content: space-between;
}

.footer-theme-toggle {
  background: transparent;
  border: 1px solid var(--sidebar-border);
  color: var(--ink-body);
  font-size: 11.5px;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 5px 10px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: all var(--transition-fast);
}

.footer-theme-toggle:hover {
  border-color: var(--terracotta);
  color: var(--ink-black);
}

.footer-link {
  font-family: "DM Mono", monospace;
  font-size: 12px;
  color: var(--ink-dim);
}

.footer-link:hover {
  color: var(--terracotta);
}

/* 5. 中间主阅读区 (Main Content) */
.docs-main {
  flex: 1;
  min-width: 0;
  padding: 40px 48px 80px;
  max-width: 900px;
  margin: 0 auto;
  box-sizing: border-box;
}

/* 顶部操作条 (Action Bar) */
.article-action-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 32px;
  padding-bottom: 16px;
  border-bottom: 1px solid var(--line-card);
}

.action-left, .action-right {
  display: flex;
  align-items: center;
  gap: 10px;
}

.doc-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  background: var(--card-bg);
  border: 1px solid var(--line-card);
  color: var(--ink-black);
  padding: 6px 14px;
  border-radius: var(--radius-sm);
  font-size: 12.5px;
  font-family: inherit;
  font-weight: 500;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.doc-btn:hover {
  border-color: var(--terracotta);
  color: var(--terracotta);
  transform: translateY(-1px);
}

.doc-btn-outline {
  text-decoration: none;
  font-family: "DM Mono", monospace;
  font-size: 12px;
  color: var(--ink-dim);
}

/* 标题与摘要区 */
.article-title-block {
  margin-bottom: 36px;
}

.article-meta-row {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: "DM Mono", monospace;
  font-size: 11px;
  color: var(--terracotta);
  font-weight: 600;
  letter-spacing: 0.05em;
  margin-bottom: 12px;
}

.meta-sep {
  color: var(--ink-dim);
}

.article-main-title {
  font-family: "Noto Serif SC", serif;
  font-size: clamp(26px, 3.2vw, 36px);
  font-weight: 800;
  color: var(--ink-black);
  line-height: 1.35;
  margin: 0 0 16px;
  letter-spacing: -0.015em;
}

.article-abstract {
  font-size: 15.5px;
  line-height: 1.85;
  color: var(--ink-body);
  margin: 0;
}

/* 6. 警告与提示盒子 (Callout Box) */
.callout-box {
  background: var(--callout-bg);
  border: 1px solid var(--callout-border);
  border-left: 4px solid var(--callout-border);
  border-radius: var(--radius-sm);
  padding: 16px 20px;
  margin: 28px 0;
  color: var(--callout-text);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.08);
}

.callout-header {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: "Noto Serif SC", serif;
  font-size: 14.5px;
  font-weight: 700;
  color: var(--terracotta);
  margin-bottom: 8px;
}

.callout-body {
  font-size: 14px;
  line-height: 1.75;
}

.callout-body p {
  margin: 0 0 8px;
}

.callout-body p:last-child {
  margin-bottom: 0;
}

.callout-box.tip {
  background: rgba(43, 121, 194, 0.08);
  border-color: rgba(43, 121, 194, 0.3);
  border-left: 4px solid #2b79c2;
  color: var(--ink-body);
}

.callout-box.tip .callout-header {
  color: #2b79c2;
}

/* 7. 文章正文排版 (Typography & Content) */
.doc-h2 {
  font-family: "Noto Serif SC", serif;
  font-size: 23px;
  font-weight: 700;
  color: var(--ink-black);
  margin: 48px 0 16px;
  padding-bottom: 8px;
  border-bottom: 1px solid var(--line-card);
  letter-spacing: -0.01em;
}

.doc-h3 {
  font-family: "Noto Serif SC", serif;
  font-size: 18.5px;
  font-weight: 600;
  color: var(--ink-black);
  margin: 36px 0 12px;
}

.doc-h4 {
  font-size: 15px;
  font-weight: 600;
  color: var(--terracotta);
  margin: 24px 0 8px;
  font-family: "DM Mono", monospace;
}

.article-body-html p {
  font-size: 15px;
  line-height: 1.85;
  color: var(--ink-body);
  margin: 0 0 16px;
}

.doc-divider {
  border: none;
  border-top: 1px solid var(--line-card);
  margin: 40px 0;
}

.doc-quote {
  border-left: 3px solid var(--terracotta);
  background: var(--card-subtle);
  margin: 20px 0;
  padding: 12px 18px;
  font-size: 14px;
  color: var(--ink-muted);
  border-radius: 0 var(--radius-sm) var(--radius-sm) 0;
}

.doc-list {
  padding-left: 24px;
  margin: 12px 0 20px;
  font-size: 14.5px;
  line-height: 1.8;
  color: var(--ink-body);
}

.doc-list li {
  margin-bottom: 6px;
}

/* 表格排版 */
.table-wrapper {
  overflow-x: auto;
  margin: 24px 0 32px;
  border: 1px solid var(--line-card);
  border-radius: var(--radius-sm);
  background: var(--card-bg);
}

.doc-table {
  width: 100%;
  border-collapse: collapse;
  font-size: 13px;
  text-align: left;
}

.doc-table th {
  background: var(--card-subtle);
  color: var(--ink-black);
  font-weight: 600;
  font-family: "DM Mono", monospace;
  padding: 10px 14px;
  border-bottom: 1px solid var(--line-card);
  white-space: nowrap;
}

.doc-table td {
  padding: 10px 14px;
  border-bottom: 1px solid var(--line-subtle);
  color: var(--ink-body);
}

.doc-table tr:last-child td {
  border-bottom: none;
}

/* 代码块 */
.code-block-wrapper {
  background: var(--code-bg);
  border: 1px solid var(--code-border);
  border-radius: var(--radius-sm);
  margin: 24px 0 32px;
  overflow: hidden;
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
}

.code-block-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 6px 14px;
  background: rgba(0, 0, 0, 0.25);
  border-bottom: 1px solid var(--code-border);
}

.code-lang-tag {
  font-family: "DM Mono", monospace;
  font-size: 10.5px;
  font-weight: 600;
  letter-spacing: 0.05em;
  color: var(--terracotta);
}

.code-copy-btn {
  background: transparent;
  border: 1px solid rgba(255, 255, 255, 0.15);
  color: var(--ink-dim);
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 3px;
  cursor: pointer;
  transition: all var(--transition-fast);
}

.code-copy-btn:hover {
  color: #ffffff;
  border-color: var(--terracotta);
}

.code-block-wrapper pre {
  margin: 0;
  padding: 18px 20px;
  overflow-x: auto;
  font-family: "DM Mono", monospace;
  font-size: 12.5px;
  line-height: 1.7;
  color: #e2deda;
}

/* 图片 */
.doc-figure {
  margin: 28px 0 36px;
  text-align: center;
}

.doc-figure img {
  max-width: 100%;
  border-radius: var(--radius-sm);
  border: 1px solid var(--line-card);
  box-shadow: var(--shadow-card);
}

.doc-figure figcaption {
  font-family: "DM Mono", monospace;
  font-size: 12px;
  color: var(--ink-dim);
  margin-top: 8px;
}

/* 尾部说明 */
.article-footer-box {
  margin-top: 56px;
  padding-top: 24px;
  border-top: 1px solid var(--line-card);
}

.footer-sign {
  display: flex;
  align-items: center;
  gap: 8px;
  font-family: "DM Mono", monospace;
  font-size: 11.5px;
  color: var(--ink-dim);
}

.footer-mark {
  color: var(--terracotta);
  font-weight: 700;
}

/* 8. 右侧目录 (TOC) */
.docs-toc {
  width: 230px;
  min-width: 230px;
  max-width: 230px;
  position: sticky;
  top: 0;
  height: 100vh;
  overflow-y: auto;
  padding: 40px 16px 40px 12px;
  box-sizing: border-box;
}

.toc-header {
  font-family: "Noto Serif SC", serif;
  font-size: 13.5px;
  font-weight: 700;
  color: var(--ink-black);
  margin-bottom: 14px;
  padding-left: 10px;
  border-left: 2px solid var(--terracotta);
}

.toc-nav {
  display: flex;
  flex-direction: column;
  gap: 2px;
}

.toc-link {
  display: block;
  font-size: 12px;
  color: var(--ink-muted);
  padding: 4px 8px;
  border-left: 2px solid transparent;
  text-decoration: none;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: all var(--transition-fast);
}

.toc-link.level-3 {
  padding-left: 18px;
  font-size: 11.5px;
}

.toc-link:hover {
  color: var(--terracotta);
}

.toc-link.active {
  color: var(--terracotta);
  font-weight: 600;
  border-left-color: var(--terracotta);
  background: var(--terracotta-wash);
  border-radius: 0 var(--radius-xs) var(--radius-xs) 0;
}

.toc-footer {
  margin-top: 24px;
  padding-left: 10px;
}

.back-top-link {
  font-family: "DM Mono", monospace;
  font-size: 11.5px;
  color: var(--ink-dim);
}

.back-top-link:hover {
  color: var(--terracotta);
}

/* 9. 响应式规则 (Responsive Design) */
@media (max-width: 1180px) {
  .docs-toc {
    display: none;
  }
}

@media (max-width: 820px) {
  .docs-topbar {
    display: flex;
  }
  .docs-sidebar {
    position: fixed;
    top: 50px;
    left: 0;
    bottom: 0;
    z-index: 850;
    transform: translateX(-100%);
    transition: transform var(--transition-smooth);
    box-shadow: 4px 0 16px rgba(0, 0, 0, 0.3);
  }
  .docs-sidebar.open {
    transform: translateX(0);
  }
  .docs-main {
    padding: 24px 20px 60px;
  }
}

/* 打印优化 (Export PDF) */
@media print {
  .reading-progress-track,
  .docs-topbar,
  .docs-sidebar,
  .docs-toc,
  .article-action-bar,
  .code-copy-btn {
    display: none !important;
  }
  .docs-layout {
    display: block !important;
  }
  .docs-main {
    max-width: 100% !important;
    padding: 0 !important;
    margin: 0 !important;
  }
  body {
    background: #ffffff !important;
    color: #000000 !important;
  }
}
"""

with open(CSS_FILE, "r", encoding="utf-8") as f:
    orig = f.read()

if "Documentation Knowledge Base Layout" not in orig:
    with open(CSS_FILE, "a", encoding="utf-8") as f:
        f.write(DOCS_CSS_ADDITIONS)
    print("styles.css updated with documentation layout successfully!")
else:
    print("styles.css already contains docs additions.")

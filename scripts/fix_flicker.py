# -*- coding: utf-8 -*-
"""
scripts/fix_flicker.py
Eliminates the "Flash of Themed Content" (FOUC / 闪烁) when navigating/loading in warm paper mode:
1. Moves theme initialization script to the top of <head> (synchronous execution before first paint).
2. Removes hardcoded data-theme="dark" from <html> tags.
3. Adds smooth theme-transition animation when clicking the theme toggle button.
"""

import os
import re

WORKSPACE_DIR = r"E:\myweb\khalil-blog"
INDEX_PATH = os.path.join(WORKSPACE_DIR, "index.html")
LCD_HTML_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-lcd-sd-card-image-display.html")
ZYNQ_HTML_PATH = os.path.join(WORKSPACE_DIR, "articles", "fpga-zynq-fir-filter.html")
CSS_PATH = os.path.join(WORKSPACE_DIR, "styles.css")

HEAD_SCRIPT = """    <!-- 彻底解决闪烁 (FOUC)：在任何 CSS 解析与页面初次绘制前同步设定主题 -->
    <script>
      (function() {
        try {
          var saved = localStorage.getItem("khalil-theme") || "light";
          document.documentElement.setAttribute("data-theme", saved);
        } catch (e) {}
      })();
    </script>"""

# =========================================================================
# Step 1: Update styles.css with smooth toggle transition
# =========================================================================
with open(CSS_PATH, "r", encoding="utf-8") as f:
    css_text = f.read()

transition_css = """
/* 丝滑主题切换过渡动画 (点击切换按钮时生效，页面跳转/刷新时无缝秒开不闪烁) */
html.theme-transition,
html.theme-transition body,
html.theme-transition .docs-sidebar,
html.theme-transition .docs-main,
html.theme-transition .docs-toc,
html.theme-transition .plate-featured-card,
html.theme-transition .project-card,
html.theme-transition .callout-box,
html.theme-transition .code-block-wrapper,
html.theme-transition .nav-item,
html.theme-transition .article-action-bar,
html.theme-transition .doc-btn {
  transition: background-color 0.22s cubic-bezier(0.16, 1, 0.3, 1),
              color 0.22s cubic-bezier(0.16, 1, 0.3, 1),
              border-color 0.22s cubic-bezier(0.16, 1, 0.3, 1),
              box-shadow 0.22s cubic-bezier(0.16, 1, 0.3, 1) !important;
}
"""

if "html.theme-transition" not in css_text:
    css_text += "\n" + transition_css

with open(CSS_PATH, "w", encoding="utf-8") as f:
    f.write(css_text)
print("Updated styles.css with theme-transition.")

# =========================================================================
# Step 2: Update HTML files to eliminate FOUC
# =========================================================================
NEW_TOGGLE_FUNC = """      function toggleTheme() {
        var html = document.documentElement;
        html.classList.add("theme-transition");
        var current = html.getAttribute("data-theme") || "light";
        var next = current === "dark" ? "light" : "dark";
        html.setAttribute("data-theme", next);
        localStorage.setItem("khalil-theme", next);
        updateThemeIcons(next);
        setTimeout(function() {
          html.classList.remove("theme-transition");
        }, 250);
      }"""

for path, name in [
    (INDEX_PATH, "index.html"),
    (ZYNQ_HTML_PATH, "fpga-zynq-fir-filter.html"),
    (LCD_HTML_PATH, "fpga-lcd-sd-card-image-display.html")
]:
    with open(path, "r", encoding="utf-8") as f:
        content = f.read()

    # 1. Remove hardcoded data-theme="dark" from <html>
    content = re.sub(r'<html\s+lang="zh-CN"\s+data-theme="dark">', '<html lang="zh-CN">', content)

    # 2. Inject HEAD_SCRIPT right after <meta charset="UTF-8" /> if not present
    if "彻底解决闪烁 (FOUC)" not in content:
        content = content.replace(
            '<meta charset="UTF-8" />',
            '<meta charset="UTF-8" />\n' + HEAD_SCRIPT
        )

    # 3. Replace toggleTheme with smooth transition version
    content = re.sub(
        r'function toggleTheme\(\)\s*\{[\s\S]*?updateThemeIcons\(next\);\s*\}',
        NEW_TOGGLE_FUNC,
        content
    )

    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated {name} to eliminate theme flicker!")


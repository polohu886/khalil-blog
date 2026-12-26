/* ==========================================================================
   Khalil Blog - Shared Editorial Interactions (assets/site.js)
   Features:
   - Unified theme manager (default: light, matches <head> FOUC script)
   - Toast notifications (replaces native alert())
   - Real Ctrl+K / Cmd+K command palette search (pages + current page headings)
   - Automatic collapsible long code blocks (.code-block-wrapper & .code-container)
   - Click-to-zoom image lightbox
   - Mobile sidebar drawer backdrop & close-on-select
   - Floating back-to-top button & reading progress bar
   - Seamless copy helpers (copyIntroText, copyMarkdownDoc, copyCode, copyCodeBlock)
   ========================================================================== */
(function () {
  "use strict";

  var ROOT = document.body.getAttribute("data-root") || "./";
  if (!ROOT.endsWith("/")) ROOT += "/";

  var SITE_PAGES = [
    {
      title: "写在前面 / 站点导读",
      url: ROOT + "index.html",
      category: "导读",
      desc: "Khalil 工程典籍首页、研究图版与文章索引",
      tags: ["home", "index", "prologue", "khalil", "首页", "导读", "fpga", "硬件"]
    },
    {
      title: "基于 Zynq-7000 + ADA107 的在线动态任意 FIR 滤波器设计与实现",
      url: ROOT + "articles/fpga-zynq-fir-filter.html",
      category: "FPGA 专著 · NEW",
      desc: "50 MSPS 实时采样、400 阶偶对称 FIR 流水线、在线重载握手与八大踩坑复盘",
      tags: ["zynq", "zynq-7000", "xc7z020", "ada107", "fir", "dsp", "axi", "gpio", "python", "mmcm", "50 msps", "滤波器"]
    },
    {
      title: "FPGA 实现 LCD 显示 SD 卡内的图片（基于 GOWIN）",
      url: ROOT + "articles/fpga-lcd-sd-card-image-display.html",
      category: "FPGA 专著 · 全文",
      desc: "24-bit RGB 消隐区同步时序推导、SDIO 4-bit 状态机与 FAT32 文件读取",
      tags: ["gowin", "gw1nr-9c", "lcd", "rgb", "sd", "sdio", "fat32", "verilog", "pll", "高云", "显示"]
    }
  ];

  // --------------------------------------------------------------------------
  // 1. Toast Notification
  // --------------------------------------------------------------------------
  var toastEl = null;
  var toastTimer = null;

  function showToast(message) {
    if (!toastEl) {
      toastEl = document.createElement("div");
      toastEl.className = "site-toast";
      toastEl.setAttribute("role", "status");
      toastEl.setAttribute("aria-live", "polite");
      document.body.appendChild(toastEl);
    }
    toastEl.textContent = message;
    toastEl.classList.add("show");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () {
      toastEl.classList.remove("show");
    }, 2200);
  }
  window.showToast = showToast;

  // --------------------------------------------------------------------------
  // 2. Unified Theme Manager (default: light to match <head> anti-FOUC script)
  // --------------------------------------------------------------------------
  function updateThemeIcons(theme) {
    var icons = document.querySelectorAll(".theme-icon");
    icons.forEach(function (icon) {
      icon.textContent = theme === "dark" ? "🌙" : "☀️";
    });
    var metaTheme = document.querySelector('meta[name="theme-color"]');
    if (metaTheme) {
      metaTheme.setAttribute("content", theme === "dark" ? "#161513" : "#fbf9f5");
    }
  }

  function applyTheme(theme, animate) {
    var html = document.documentElement;
    if (animate) {
      html.classList.add("theme-transition");
    }
    html.setAttribute("data-theme", theme);
    try {
      localStorage.setItem("khalil-theme", theme);
    } catch (e) {}
    updateThemeIcons(theme);
    if (animate) {
      setTimeout(function () {
        html.classList.remove("theme-transition");
      }, 260);
    }
  }

  window.toggleTheme = function () {
    var current = document.documentElement.getAttribute("data-theme") || "light";
    var next = current === "dark" ? "light" : "dark";
    applyTheme(next, true);
  };

  (function initTheme() {
    var saved = "light";
    try {
      saved = localStorage.getItem("khalil-theme") || "light";
    } catch (e) {}
    applyTheme(saved, false);
  })();

  // --------------------------------------------------------------------------
  // 3. Clipboard Helpers (graceful fallback + toast)
  // --------------------------------------------------------------------------
  function writeClipboard(text, onSuccess) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      navigator.clipboard.writeText(text).then(onSuccess).catch(function () {
        fallbackCopy(text, onSuccess);
      });
    } else {
      fallbackCopy(text, onSuccess);
    }
  }

  function fallbackCopy(text, onSuccess) {
    var ta = document.createElement("textarea");
    ta.value = text;
    ta.style.position = "fixed";
    ta.style.opacity = "0";
    document.body.appendChild(ta);
    ta.select();
    try {
      document.execCommand("copy");
      onSuccess();
    } catch (e) {
      showToast("复制失败，请手动选择复制");
    }
    document.body.removeChild(ta);
  }

  window.copyIntroText = function () {
    var block = document.querySelector(".article-title-block");
    if (!block) return;
    writeClipboard(block.innerText.trim(), function () {
      showToast("✓ 卷首导读已复制到剪贴板");
    });
  };

  window.copyMarkdownDoc = function () {
    var raw = document.getElementById("raw-markdown-content");
    if (!raw) {
      showToast("当前页面暂无 Markdown 原文");
      return;
    }
    writeClipboard(raw.textContent, function () {
      showToast("✓ Markdown 全文已复制到剪贴板");
    });
  };

  function handleCodeCopy(btn) {
    if (!btn) return;
    var container = btn.closest(".code-block-wrapper, .code-container");
    if (!container) return;
    var codeEl = container.querySelector("pre code") || container.querySelector("pre");
    if (!codeEl) return;
    var text = codeEl.textContent || "";
    writeClipboard(text, function () {
      var orig = btn.dataset.origLabel || btn.textContent;
      btn.dataset.origLabel = orig;
      btn.textContent = "已复制 ✓";
      btn.classList.add("copied");
      showToast("✓ 代码已复制到剪贴板");
      setTimeout(function () {
        btn.textContent = orig;
        btn.classList.remove("copied");
      }, 1800);
    });
  }

  window.copyCodeBlock = handleCodeCopy;
  window.copyCode = handleCodeCopy;

  // --------------------------------------------------------------------------
  // 4. Collapsible Long Code Blocks (> 28 lines)
  // --------------------------------------------------------------------------
  var COLLAPSE_LINE_THRESHOLD = 28;

  function initCollapsibleCodeBlocks() {
    var blocks = document.querySelectorAll(".code-block-wrapper, .code-container");
    blocks.forEach(function (block) {
      if (block.dataset.collapsibleInit) return;
      var pre = block.querySelector("pre");
      if (!pre || pre.classList.contains("module-diagram")) return;

      var raw = (pre.textContent || "").replace(/\r\n/g, "\n");
      var lines = raw.replace(/\n$/, "").split("\n").length;
      if (lines <= COLLAPSE_LINE_THRESHOLD) return;

      block.dataset.collapsibleInit = "1";
      block.classList.add("code-collapsible", "is-collapsed");

      var header = block.querySelector(".code-block-header, .code-header");
      var headerToggle = null;
      if (header) {
        var langTag = header.querySelector(".code-lang-tag, .code-lang");
        if (langTag && !header.querySelector(".code-line-count")) {
          var countSpan = document.createElement("span");
          countSpan.className = "code-line-count";
          countSpan.textContent = "· " + lines + " 行";
          langTag.insertAdjacentElement("afterend", countSpan);
        }

        headerToggle = document.createElement("button");
        headerToggle.type = "button";
        headerToggle.className = "code-toggle-btn";
        headerToggle.textContent = "展开";

        var copyBtn = header.querySelector(".code-copy-btn, .copy-btn");
        if (copyBtn) {
          var btnGroup = document.createElement("div");
          btnGroup.className = "code-header-actions";
          copyBtn.parentNode.insertBefore(btnGroup, copyBtn);
          btnGroup.appendChild(headerToggle);
          btnGroup.appendChild(copyBtn);
        } else {
          header.appendChild(headerToggle);
        }
      }

      var expandBar = document.createElement("button");
      expandBar.type = "button";
      expandBar.className = "code-expand-bar";
      expandBar.textContent = "展开完整代码（" + lines + " 行） ↓";
      block.appendChild(expandBar);

      function toggle() {
        var collapsed = block.classList.toggle("is-collapsed");
        if (headerToggle) {
          headerToggle.textContent = collapsed ? "展开" : "收起";
        }
        expandBar.textContent = collapsed
          ? "展开完整代码（" + lines + " 行） ↓"
          : "收起代码 ↑";
        if (collapsed) {
          var rect = block.getBoundingClientRect();
          if (rect.top < 0) {
            block.scrollIntoView({ behavior: "smooth", block: "start" });
          }
        }
      }

      if (headerToggle) headerToggle.addEventListener("click", toggle);
      expandBar.addEventListener("click", toggle);
    });
  }

  // --------------------------------------------------------------------------
  // 5. Image Lightbox (click to zoom)
  // --------------------------------------------------------------------------
  function initLightbox() {
    var imgs = document.querySelectorAll(".docs-main img");
    if (!imgs.length) return;

    var overlay = document.createElement("div");
    overlay.className = "img-lightbox";
    overlay.innerHTML =
      '<div class="img-lightbox-inner">' +
      '  <img src="" alt="" />' +
      '  <div class="img-lightbox-caption"></div>' +
      '</div>';
    document.body.appendChild(overlay);

    var lightImg = overlay.querySelector("img");
    var caption = overlay.querySelector(".img-lightbox-caption");

    function close() {
      overlay.classList.remove("open");
      document.body.style.overflow = "";
    }

    overlay.addEventListener("click", function (e) {
      if (e.target === overlay || e.target === lightImg) {
        close();
      }
    });

    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && overlay.classList.contains("open")) {
        close();
      }
    });

    imgs.forEach(function (img) {
      img.addEventListener("click", function () {
        lightImg.src = img.currentSrc || img.src;
        lightImg.alt = img.alt || "";
        var fig = img.closest("figure");
        var capText = "";
        if (fig) {
          var fc = fig.querySelector("figcaption");
          if (fc) capText = fc.textContent.trim();
        }
        if (!capText) capText = img.alt || "";
        caption.textContent = capText;
        caption.style.display = capText ? "block" : "none";
        overlay.classList.add("open");
        document.body.style.overflow = "hidden";
      });
    });
  }

  // --------------------------------------------------------------------------
  // 6. Ctrl+K / Cmd+K Command Palette Search Modal
  // --------------------------------------------------------------------------
  var searchModal = null;
  var searchInput = null;
  var searchList = null;
  var searchItems = [];
  var currentResults = [];
  var selectedIndex = 0;

  function collectPageHeadings() {
    var headings = document.querySelectorAll(".docs-main h2[id], .docs-main h3[id], .docs-main .callout-box[id]");
    var items = [];
    headings.forEach(function (el) {
      var titleEl = el.classList.contains("callout-box")
        ? el.querySelector(".callout-title")
        : el;
      if (!titleEl) return;
      var text = titleEl.textContent.replace(/\s+/g, " ").trim();
      if (!text || text.length < 2) return;
      items.push({
        title: text,
        url: "#" + el.id,
        category: el.tagName === "H2" ? "本页章节" : "本页小节",
        desc: "跳转到当前页面对应位置",
        tags: [text.toLowerCase()]
      });
    });
    return items;
  }

  function buildSearchModal() {
    if (searchModal) return;
    searchItems = SITE_PAGES.concat(collectPageHeadings());

    var backdrop = document.createElement("div");
    backdrop.className = "search-modal-backdrop";
    backdrop.innerHTML =
      '<div class="search-modal" role="dialog" aria-modal="true" aria-label="站内搜索">' +
      '  <div class="search-modal-head">' +
      '    <span class="search-modal-icon">🔍</span>' +
      '    <input type="text" class="search-modal-input" placeholder="搜索文档、技术关键词或本页章节..." autocomplete="off" />' +
      '    <kbd class="search-modal-esc">ESC</kbd>' +
      '  </div>' +
      '  <div class="search-modal-results"></div>' +
      '  <div class="search-modal-foot">' +
      '    <span><kbd>↑</kbd><kbd>↓</kbd> 选择</span>' +
      '    <span><kbd>↵</kbd> 跳转</span>' +
      '    <span><kbd>ESC</kbd> 关闭</span>' +
      '  </div>' +
      '</div>';
    document.body.appendChild(backdrop);

    searchModal = backdrop;
    searchInput = backdrop.querySelector(".search-modal-input");
    searchList = backdrop.querySelector(".search-modal-results");

    backdrop.addEventListener("click", function (e) {
      if (e.target === backdrop) closeSearchModal();
    });

    searchInput.addEventListener("input", function () {
      renderSearchResults(searchInput.value);
    });

    searchInput.addEventListener("keydown", function (e) {
      if (e.key === "ArrowDown") {
        e.preventDefault();
        if (currentResults.length) {
          selectedIndex = (selectedIndex + 1) % currentResults.length;
          updateSelectedResult();
        }
      } else if (e.key === "ArrowUp") {
        e.preventDefault();
        if (currentResults.length) {
          selectedIndex = (selectedIndex - 1 + currentResults.length) % currentResults.length;
          updateSelectedResult();
        }
      } else if (e.key === "Enter") {
        e.preventDefault();
        if (currentResults[selectedIndex]) {
          navigateToResult(currentResults[selectedIndex]);
        }
      } else if (e.key === "Escape") {
        closeSearchModal();
      }
    });
  }

  function escapeHtml(str) {
    return str
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function renderSearchResults(query) {
    var q = (query || "").trim().toLowerCase();
    if (!q) {
      currentResults = searchItems.slice(0, 12);
    } else {
      currentResults = searchItems.filter(function (item) {
        var hay = (item.title + " " + item.desc + " " + item.category + " " + item.tags.join(" ")).toLowerCase();
        return hay.indexOf(q) !== -1;
      });
    }
    selectedIndex = 0;

    if (!currentResults.length) {
      searchList.innerHTML = '<div class="search-empty">未找到匹配文档或章节</div>';
      return;
    }

    searchList.innerHTML = currentResults
      .map(function (item, idx) {
        return (
          '<a class="search-result-item' + (idx === 0 ? " selected" : "") + '" href="' + escapeHtml(item.url) + '" data-idx="' + idx + '">' +
          '  <div class="search-result-main">' +
          '    <span class="search-result-title">' + escapeHtml(item.title) + '</span>' +
          '    <span class="search-result-desc">' + escapeHtml(item.desc) + '</span>' +
          '  </div>' +
          '  <span class="search-result-cat">' + escapeHtml(item.category) + '</span>' +
          '</a>'
        );
      })
      .join("");

    searchList.querySelectorAll(".search-result-item").forEach(function (el) {
      el.addEventListener("click", function (e) {
        e.preventDefault();
        var i = parseInt(el.getAttribute("data-idx"), 10);
        if (currentResults[i]) navigateToResult(currentResults[i]);
      });
      el.addEventListener("mouseenter", function () {
        selectedIndex = parseInt(el.getAttribute("data-idx"), 10);
        updateSelectedResult();
      });
    });
  }

  function updateSelectedResult() {
    var items = searchList.querySelectorAll(".search-result-item");
    items.forEach(function (el, i) {
      if (i === selectedIndex) {
        el.classList.add("selected");
        el.scrollIntoView({ block: "nearest" });
      } else {
        el.classList.remove("selected");
      }
    });
  }

  function navigateToResult(item) {
    closeSearchModal();
    if (item.url.startsWith("#")) {
      var target = document.getElementById(item.url.slice(1));
      if (target) {
        target.scrollIntoView({ behavior: "smooth", block: "start" });
        history.replaceState(null, "", item.url);
      }
    } else {
      window.location.href = item.url;
    }
  }

  function openSearchModal(initialQuery) {
    buildSearchModal();
    searchModal.classList.add("open");
    document.body.style.overflow = "hidden";
    searchInput.value = initialQuery || "";
    renderSearchResults(searchInput.value);
    setTimeout(function () {
      searchInput.focus();
      searchInput.select();
    }, 30);
  }

  function closeSearchModal() {
    if (!searchModal) return;
    searchModal.classList.remove("open");
    document.body.style.overflow = "";
  }

  window.openSearchModal = openSearchModal;

  window.filterSidebarNav = function (query) {
    var q = (query || "").trim().toLowerCase();
    var items = document.querySelectorAll("#sidebar-nav-tree .nav-item");
    items.forEach(function (item) {
      var text = item.textContent.toLowerCase();
      item.style.display = !q || text.indexOf(q) !== -1 ? "flex" : "none";
    });
  };

  function initSearchBindings() {
    document.addEventListener("keydown", function (e) {
      if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === "k") {
        e.preventDefault();
        if (searchModal && searchModal.classList.contains("open")) {
          closeSearchModal();
        } else {
          openSearchModal("");
        }
      }
    });

    var sidebarSearchBox = document.querySelector(".sidebar-search");
    if (sidebarSearchBox) {
      var kbd = sidebarSearchBox.querySelector("kbd");
      if (kbd) {
        kbd.style.cursor = "pointer";
        kbd.title = "打开全文搜索 (Ctrl+K)";
        kbd.addEventListener("click", function (e) {
          e.stopPropagation();
          openSearchModal("");
        });
      }
    }
  }

  // --------------------------------------------------------------------------
  // 7. Mobile Sidebar Drawer + Backdrop + Close on Link Click
  // --------------------------------------------------------------------------
  function initSidebarDrawer() {
    var sidebarToggle = document.getElementById("sidebar-toggle");
    var sidebar = document.getElementById("docs-sidebar");
    if (!sidebar) return;

    var backdrop = document.createElement("div");
    backdrop.className = "sidebar-backdrop";
    document.body.appendChild(backdrop);

    function closeSidebar() {
      sidebar.classList.remove("open");
      backdrop.classList.remove("open");
    }

    if (sidebarToggle) {
      sidebarToggle.addEventListener("click", function () {
        var isOpen = sidebar.classList.toggle("open");
        backdrop.classList.toggle("open", isOpen);
      });
    }

    backdrop.addEventListener("click", closeSidebar);

    sidebar.querySelectorAll(".nav-item").forEach(function (item) {
      item.addEventListener("click", function () {
        var href = item.getAttribute("href");
        if (href && href.startsWith("#")) {
          sidebar.querySelectorAll(".nav-item").forEach(function (el) {
            el.classList.remove("active");
          });
          item.classList.add("active");
        }
        closeSidebar();
      });
    });
  }

  // --------------------------------------------------------------------------
  // 8. Reading Progress Bar + Floating Back-to-Top + ScrollSpy
  // --------------------------------------------------------------------------
  function initScrollEnhancements() {
    var fab = document.createElement("button");
    fab.type = "button";
    fab.className = "fab-back-top";
    fab.title = "回到顶部";
    fab.setAttribute("aria-label", "回到顶部");
    fab.textContent = "↑";
    fab.addEventListener("click", function () {
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    document.body.appendChild(fab);

    var bar = document.getElementById("reading-progress");
    var isHome = !!document.getElementById("prologue");
    var tocLinks = Array.from(document.querySelectorAll(".toc-link"));

    function onScroll() {
      var winScroll = document.documentElement.scrollTop || document.body.scrollTop;
      var height = document.documentElement.scrollHeight - document.documentElement.clientHeight;
      var scrolled = height > 0 ? (winScroll / height) * 100 : 0;
      if (bar) bar.style.width = scrolled + "%";

      fab.classList.toggle("visible", winScroll > 420);

      if (tocLinks.length) {
        var scrollPos = winScroll + 160;
        var currentActive = null;

        if (isHome) {
          var homeIds = ["prologue", "notice", "chapter-01", "plate-zynq", "plate-gowin", "cards-grid-title", "chapter-02", "chapter-03", "about"];
          homeIds.forEach(function (id) {
            var el = document.getElementById(id);
            if (el && el.offsetTop <= scrollPos) {
              currentActive = id;
            }
          });
        } else {
          var headers = document.querySelectorAll(".docs-main h2[id], .docs-main h3[id], .docs-main .callout-box[id]");
          headers.forEach(function (h) {
            if (h.offsetTop <= scrollPos) {
              currentActive = h.id;
            }
          });
        }

        if (currentActive) {
          tocLinks.forEach(function (a) {
            a.classList.toggle("active", a.getAttribute("href") === "#" + currentActive);
          });
        }
      }
    }

    window.addEventListener("scroll", onScroll, { passive: true });
    onScroll();
  }

  // --------------------------------------------------------------------------
  // 9. Local KaTeX Auto-Render (only when katex script is loaded on page)
  // --------------------------------------------------------------------------
  function initKaTeX() {
    if (typeof renderMathInElement === "function") {
      renderMathInElement(document.body, {
        delimiters: [
          { left: "$$", right: "$$", display: true },
          { left: "$", right: "$", display: false }
        ],
        throwOnError: false
      });
    }
  }

  document.addEventListener("DOMContentLoaded", function () {
    initKaTeX();
    initCollapsibleCodeBlocks();
    initLightbox();
    initSearchBindings();
    initSidebarDrawer();
    initScrollEnhancements();
  });
})();

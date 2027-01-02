# Khalil — Digital Systems & Engineering Monograph

个人工程典籍与硬件手记静态站点，记录数字逻辑设计（FPGA / Verilog HDL）、高速信号处理、通信总线与底层体系结构推演。

- **在线访问**：https://polohu.page/
- **设计系统**：[DESIGN.md](./DESIGN.md)（暖纸陶土红 Editorial Bookish 排版规范）

---

## 已收录工程专著

| 篇目 | 主题与要点 | 原文 |
| --- | --- | --- |
| **Zynq-7000 动态任意 FIR 滤波器** | 50 MSPS 实时采样、400 阶偶对称滤波流水线、在线重载握手与踩坑复盘 | [HTML](./articles/fpga-zynq-fir-filter.html) · [MD](./posts/fpga-zynq-fir-filter.md) |
| **GOWIN LCD 显示 SD 卡图片** | 24-bit RGB 消隐区同步时序推导、SDIO 物理层状态机与 FAT32 文件读取 | [HTML](./articles/fpga-lcd-sd-card-image-display.html) · [MD](./posts/fpga-lcd-sd-card-image-display.md) |

---

## 站点特性

- **三栏典籍阅读布局**：左侧分类导航树 + 中间沉浸阅读区 + 右侧本页目录（ScrollSpy 联动）
- **全局命令搜索（`Ctrl+K` / `⌘K`）**：支持检索已发布专著与当前页面任意章节，键盘上下键跳转
- **长代码自动折叠**：超过 28 行的代码块自动折叠并显示行数，保留一键完整复制与 Toast 提示
- **图片灯箱缩放**：点击正文任意时序图/波形图即可放大浏览
- **本地 KaTeX 公式渲染**：离线可用的数学公式排版，不依赖外部 CDN
- **暖纸 / 深色双主题**：`<head>` 同步初始化主题，避免首屏闪烁
- **SEO 与订阅**：canonical / Open Graph / Twitter Card、`sitemap.xml`、`feed.xml`

---

## 本地预览

纯静态站点。修改 `posts/` 中的 Markdown 后先编译，再启动本地服务器：

```bash
python scripts/build_docs.py
python -m http.server 8000
```

浏览器打开 `http://localhost:8000` 即可预览。站点使用相对路径，因此本地根路径与 `https://polohu.page/` 均可正常加载。

---

## 自定义域名与 GitHub Pages

仓库根目录包含 `CNAME`（`polohu.page`）。将域名 DNS 指向 GitHub Pages 后，站点会以根路径 `https://polohu.page/` 发布。

`.github/workflows/build-and-deploy.yml` 会在 Pull Request 与 `main` 推送时运行 `scripts/build_docs.py` 并校验生成结果。GitHub Pages 继续从 `main` 分支根目录发布静态文件，因此 `CNAME`、文章页、站点地图和 RSS 会随合并自动上线。

---

## 目录结构

```text
khalil-blog/
├── index.html              # 首页导读与工程图版
├── styles.css              # 全站样式与明暗主题令牌
├── DESIGN.md               # 设计系统说明
├── CNAME                   # 自定义域名 polohu.page
├── sitemap.xml             # 站点地图
├── feed.xml                # RSS 订阅
├── articles/               # 编译后的专著 HTML 页面
├── posts/                  # 原始 Markdown 文稿
├── assets/
│   ├── favicon.svg         # 站标（K. 暖纸陶土红）
│   ├── site.js             # 全局交互脚本
│   ├── images/             # 文章配图
│   ├── posts/              # 文章配图
│   └── vendor/             # 本地 KaTeX 与 Marked 依赖
├── scripts/
│   └── build_docs.py       # Markdown -> HTML / sitemap / RSS 编译脚本
└── .github/workflows/
    └── build-and-deploy.yml
```

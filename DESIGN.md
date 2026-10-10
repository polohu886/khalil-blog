# Khalil Blog - The Claude Bookish Design System (DESIGN.md)

本文档定义了 Khalil Blog 的官方设计系统、CSS 变量字典与页面装帧规制。全站严格贯彻 **Anthropic Claude 官方标志性的“经典典籍 / 象牙暖纸 / 陶土墨印（Editorial Bookish & Warm Parchment）”** 高奢美学。

---

## 1. 核心设计原则 (Design Principles)

1. **温润未漂白的书卷底色（Warm Ivory Paper）**：
   - 告别刺眼的纯白与数码蓝光，底色使用天然书纸暖白色（`#fbf9f5`），长时间注视温润舒适。
2. **Anthropic 标志性陶土红（Terracotta / Clay Accent）**：
   - 注入 Claude 最具代表性的陶土红（`#cc5a36`），用于重点标题、章节序号与链接高亮。
3. **典雅宋体与学术装帧（Literary Typography & Plate Framing）**：
   - 大字与标题选用思源宋体（`Noto Serif SC` / `Georgia`），搭配打字机等宽体（`DM Mono`）；
   - 工程项目以典籍图版（`PLATE I` 双细线双框）装帧呈现，兼具学术文献与硬件极客质感。

---

## 2. 官方设计令牌 (Tokens)

```css
:root {
  /* 暖调书卷色系 */
  --paper-bg: #fbf9f5;          /* 象牙暖白书纸底色 */
  --page-surface: #ffffff;      /* 纯白纸张卡片 */
  --surface-subtle: #f5f1ea;    /* 凹陷书页微色 */
  --surface-hover: #f3efe6;     /* 悬停暖光 */
  
  --line-warm: #e8e4dc;         /* 书籍毛边线 */
  --line-strong: #d3cdc1;
  
  --ink-black: #1f1e1d;         /* 浓郁温润浓墨 (深意式浓缩墨) */
  --ink-body: #3d3935;          /* 暖炭灰 (舒适书籍印刷正文) */
  --ink-muted: #706b65;         /* 暖石灰 (说明与副标) */
  --ink-dim: #969088;           /* 卷末与页码数字 */
  
  --terracotta: #cc5a36;        /* Claude 标志性陶土红 */
  --terracotta-hover: #b84b28;
  --terracotta-wash: #f7eeea;   /* 陶土微光浅底 */
  --terracotta-border: #f0d5cc;

  --shadow-book: 0 1px 3px rgba(31, 30, 29, 0.04), 0 6px 16px -2px rgba(31, 30, 29, 0.03);
  --shadow-plate: 0 4px 20px -2px rgba(31, 30, 29, 0.06), 0 0 0 1px var(--line-warm);
}
```

---

## 3. 标准装帧规制

- **卷首题头 (Monograph Header)**：`Khalil.` 优雅衬线标记 + 全卷章节导航。
- **图版装帧 (Engineering Plate)**：古典工程专著双线内衬框，带图版编号（`PLATE I`）与参数规格表。
- **章回分割 (Ornament Divider)**：经典星号印记 `* * *`。
- **代码块 (Warm Espresso Code Block)**：深意式浓缩暖黑背景（`#181716`）搭配陶土色细节。
- **卷尾志 (Colophon Footer)**：古典章节节号（`§`）与数字印制志。

# 原文挡板（v2026121601 起）

阅读器「原文」页工具栏新增「挡板」按钮：

- 开启后正文按段／按行切块，整块盖上斜纹蒙版，文字不可见；
- 点任意一块 → 揭开该段，再点 → 盖回去；
- 顶部条提供「全部揭开 / 全部盖住」；
- 挡板状态与每页的揭开记录写进 `localStorage['dx_reader_v1_<profileId>']`，翻页、切书、重进应用都保持；
- 从背诵卡或侧栏题目跳转时自动揭开命中的那一段（`<mark id="rdr-mark">` 所在块），其余仍遮住；
- 导入 PDF 的原版模式下自动隐藏该按钮。

实现：`reader/reader.js` 中 `st.cover` + `reveal{}` + `renderPage()` 分块（`rdr-reflowed` 时按 `\n{2,}`，原文换行模式按 `\n`）；样式 `.rdr-paper.masking .rdr-blk`。

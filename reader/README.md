# 原文阅读器（v2026121501 起内置）

模块位置：`index_v72.html` 内联，`<style id="dx-reader-css">` + `<script id="dx-read-data">` + `<script id="dx-reader-js">`
源文件：`reader/reader.css`、`reader/reader.js`、`reader/reader_struct.json`（章节/题目结构）
构建：`python3 reader/build_reader.py` 重新生成结构；`python3 reader/inject.py <VER> index_vNN.html` 由 `index_v69.html` 生成完整页面

## 两种模式
1. **原文模式（默认，纯离线）**：渲染 `window.DX_PDF_PAGES` 逐页文字（与题库同一份资料），页码 = PDF 页序号；侧栏章节 → 章首页，章节下题目 → 该题所在页并标黄。支持搜索、字号、自动合段/原文换行、←→ 翻页。
2. **原版模式（导入一次即可）**：`＋导入 PDF` → IndexedDB(`dxreader_pdf`) → 内嵌 pdf.js 3.11.174 渲染，与原 PDF 逐页一致；有 outline 用书签目录，否则页码网格。永久离线。

## 原文挡板（v2026121601 起）
工具栏「挡板」：整页盖斜纹蒙版，点一段揭开、再点盖回；「全部揭开/全部盖住」；揭开记录按 `book|page`→块序号保存。

## 原文划掉（v2026121602 起）
工具栏「划掉」（与「挡板」互斥）：开启后点一段画横线（`line-through`，文字仍可读，不删除），再点取消；「本页全划 / 本页清空」；记录存 `localStorage['dx_reader_v1_<profileId>'].struck`（`book|page`→块序号），刷新重开都保留；关闭划线模式后横线照样显示；导入 PDF 模式下隐藏该按钮。

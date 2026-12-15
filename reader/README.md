# 原文阅读器（v2026121501 起内置）

模块位置：`index_v70.html` 内联，`<style id="dx-reader-css">` + `<script id="dx-read-data">` + `<script id="dx-reader-js">`
源文件：`reader/reader.css`、`reader/reader.js`、`reader/reader_struct.json`（章节/题目结构）
构建：`python3 reader/build_reader.py` 重新生成结构；`python3 reader/inject.py` 由 `index_v69.html` 生成 `index_v70.html`

## 两种模式
1. **原文模式（默认，纯离线）**：渲染 `window.DX_PDF_PAGES` 逐页文字（与题库同一份资料），页码 = PDF 页序号；侧栏章节 → 章首页，章节下题目 → 该题所在页并标黄。支持搜索、字号、自动合段/原文换行、←→ 翻页。
2. **原版模式（导入一次即可）**：`＋导入 PDF` → IndexedDB(`dxreader_pdf`) → 内嵌 pdf.js 3.11.174 渲染，与原 PDF 逐页一致；有 outline 用书签目录，否则页码网格。永久离线。

## 页码口径
`pages.json` 下标 i = PDF 第 i+1 页；卡片 `source` 里的 `pN` = PDF 页序号。
印刷页 + offset = PDF 页：校体 4、生理 3、训练 3。

## 入口
- 顶部导航「原文」、首页「原文阅读」按钮
- 背诵卡教材条「翻整本原文」按钮 → `DXReader.openCard(id, sub, page)`
- `window.DXReader.open(bookId, page, qid)` / `.go(page)`

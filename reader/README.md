# 原文阅读器（v2026121501 起内置）

模块位置：`index_v70.html` 内联，`<style id="dx-reader-css">` + `<script id="dx-read-data">` + `<script id="dx-reader-js">`
源文件：`reader/reader.css`、`reader/reader.js`、`reader/reader_struct.json`（章节/题目结构）
构建：`python3 reader/build_reader.py` 重新生成结构；`python3 reader/inject.py` 由 `index_v69.html` 生成 `index_v70.html`

## 两种模式
1. **原文模式（默认，纯离线）**：渲染 `window.DX_PDF_PAGES` 逐页文字（与题库同一份资料），
   页码 = PDF 页序号；侧栏章节 → 章首页，章节下题目 → 该题所在页并标黄。
   支持搜索、字号、自动合段/原文换行、←→ 翻页。
2. **原版模式（导入一次即可）**：`＋导入 PDF` → IndexedDB(`dxreader_pdf`) → 内嵌 pdf.js 3.11.174 渲染，
   与原 PDF 逐页一致；有 outline 用书签目录，否则页码网格。永久离线。

## 页码口径
`pages.json` 下标 i = PDF 第 i+1 页；卡片 `source` 里的 `pN` = PDF 页序号。
印刷页 + offset = PDF 页：校体 4、生理 3、训练 3。

## 入口
- 顶部导航「原文」、首页「原文阅读」按钮
- 背诵卡教材条「翻整本原文」按钮 → `DXReader.openCard(id, sub, page)`
- `window.DXReader.open(bookId, page, qid)` / `.go(page)`

## 原文划掉（v2026121602 起）

阅读器「原文」页工具栏新增「划掉」按钮（与「挡板」互斥，开一个自动关另一个）：

- 开启后点击任意段落 → 该段文字画一条横线（`line-through`，文字保留可读，不删除）；再点一下取消；
- 顶部条提供「本页全划 / 本页清空」；
- 划掉记录按 `book|page` → 段落序号存进 `localStorage['dx_reader_v1_<profileId>'].struck`，刷新、重开应用、翻页切书都保留；
- 不开启划掉模式时，已划掉的段落照样显示横线；
- 与挡板可叠加：挡板里揭开的段落若已划掉，同样显示横线；
- 导入 PDF 的原版模式下自动隐藏该按钮。

## 果子 + 唯体 双资料（v2026121603 起）

- 内置原文三本书（校体 91 页 / 生理 128 页 / 训练 84 页）全部是 **果子** 资料；唯体逐页原文不在应用里（旧云端 CDN 已 404）。
- 新增 **唯体 · 学校体育学（整理版）161 题** 与 **唯体 · 运动训练学（整理版）211 题** 两本：
  数据源为 `index_v69.html` 里的 `window.DX_ALT`（唯体版·已整理 332 条，剔除误挂的 SF0036）
  + `window.DX_WEITI.N`（仅唯体的背诵手册原文照录 41 条），按 `reader_struct.json` 的果子章节归类，
  一题一"页"（上一题/下一题），页眉带唯体原书页码；
  目录章节 → 本章第一题，章节下题目 → 该题；搜索、字号、自动合段、挡板、划掉全部可用并持久化。
- 构建：`python3 reader/build_wt.py` 生成 `reader/wt_struct.json`，`inject.py` 注入 `<script id="dx-read-wt">window.DX_READ_WT=…`。
- 唯体如要「逐页原书一模一样」，需用户用「＋导入 PDF」导入唯体 PDF 原件（走原版模式）。

## 记忆上次页面 / 续看（v2026121604 起）

- `reader/view_restore.js`（`inject.py` 注入为 `<script id="dx-view-restore">`，最后加载）：
  - 包一层 `window.navigate`，每次跳转把 `{view, ts, card?, pool?}` 存 `localStorage['dx_last_view_v1']`（`library` 下处于「真题文章」时记为 `examarticles`）；
  - 打开软件 `DOMContentLoaded + 260ms` 自动恢复：`study` 走 `startStudy(pool, cardId)` 回到同一张背诵卡；`examarticles` 走 `gotoExamArticles()`；其余 `navigate(view)`；原文页 DOM 懒创建时 90ms 后补跳一次确保高亮；
  - 包 `window.renderStudyCard`，背诵页换卡不经过 navigate 时也补记当前卡片（裸全局 `state` 是 `let`，不能读 `window.state`）。
- `reader/reader.js`：新增滚动位置记忆 `localStorage['dx_reader_sy_v1_<pid>'] = {book,page,y}`（滚动 450ms 防抖保存）；`show()` 末尾 `restoreScroll()` 在 380ms/800ms 两次校正滚回上次段落位置；原有 `dx_reader_v1_<pid>` 继续保存书/页/字号/挡板/划掉等。
- 验证脚本：`reader/test_restore.py`（原文恢复含滚动、首页、背诵卡、真题文章、单词、手机端）。

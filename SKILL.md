---
name: ob-med-slides-builder
description: >-
  從 Obsidian 神經醫學知識庫（~/GITHUB/OB/Research/Neurology/notes 與 sources/ 原文 PDF）出發，
  針對使用者指定的醫學主題，製作「零合成圖、全採用論文原圖且每頁附出處與 DOI」的互動式 HTML 簡報、
  PowerPoint 投影片（.pptx）與／或 1080p 繁體中文有聲衛教影片（.mp4 + .srt）。
  當使用者給定一個醫學／衛教主題並要求從 OB 筆記找資料與論文原圖來做互動式 HTML、投影片或影片時觸發。
---

# OB 醫學衛教簡報與影片製作工作流（ob-med-slides-builder）

本 Skill 將「從 Obsidian 論文筆記 → 擷取原始期刊 PDF 原圖 → 製作互動式 HTML 簡報 / PPTX / 1080p 有聲衛教影片 → 視覺品管 → 待確認後同步 Obsidian」封裝為標準可重複流程。

---

## 核心鐵則（不可違反）

1. **只用論文原圖，絕不合成假圖**：所有醫學機制圖、影像分期圖、數據圖表一律從 `~/GITHUB/OB/Research/Neurology/sources/` 的原始期刊 PDF 以 300 DPI 擷取，**禁止**使用 AI 生圖或手繪假醫學圖取代論文原圖。
2. **每頁必附出處**：凡含原圖或實證數據之頁面，頁尾必須標註 `作者 (年份) 期刊名, Fig. X | DOI / PMID`，末頁須附完整參考文獻清單，並另輸出 `圖片來源與文獻出處清單.md`。
3. **遵守 Obsidian 知識庫規則（`OB/AGENTS.md`）**：
   - 僅檢索與當前主題相關的筆記，不讀取私人敏感資訊。
   - 筆記內容作為參考，關鍵數據與圖號需與原文 PDF 核對。
   - **完成後先展示擬寫入 Obsidian 的摘要內容，經使用者確認後才寫入 `OB/Research/Neurology/syntheses/`。**

---

## 標準 6 步驟執行流程

### Step 1：檢索相關 OB 筆記與原文 PDF
1. 在 `~/GITHUB/OB/Research/Neurology/notes` 依主題關鍵字搜尋相關閱讀筆記（優先找 Review、Guideline、Staging、大型世代或臨床試驗筆記）。
2. 同步檢查 `~/GITHUB/OB/Research/Neurology/syntheses/` 是否有既有綜述，以及 `~/GITHUB/OB/Research/Neurology/sources/` 中對應的原文 PDF 路徑（筆記 frontmatter 通常含 `pdf:` 欄位）。
3. 篩選出 **3–6 篇核心論文**（涵蓋：背景與機制、核心診斷／治療證據、比較與限制）。

### Step 2：掃描並擷取高解析度論文原圖（300 DPI）
使用本 Skill 附帶的 `scripts/extract_pdf_figures.py`（透過 `uv run --with pymupdf` 執行，不污染系統 Python）：
```bash
# 1. 列出候選 PDF 每頁的 Figure 標題與圖片座標
uv run --with pymupdf python3 ~/.gemini/config/skills/ob-med-slides-builder/scripts/extract_pdf_figures.py inspect "<PDF路徑>"

# 2. 渲染候選整頁預覽以確認精準裁切框
uv run --with pymupdf python3 ~/.gemini/config/skills/ob-med-slides-builder/scripts/extract_pdf_figures.py page "<PDF路徑>" <頁碼> "<輸出預覽PNG>"

# 3. 依座標以 300 DPI 精準裁切原圖（不含周邊正文雜訊）
uv run --with pymupdf python3 ~/.gemini/config/skills/ob-med-slides-builder/scripts/extract_pdf_figures.py crop "<PDF路徑>" <頁碼> <x0,y0,x1,y1> "<輸出原圖PNG>"
```
- **強制視覺驗收**：每張裁切後的原圖都必須用 `read_file` 實際檢視，確認無切邊、文字清晰、長寬比正確，並核對原圖編號（`Fig. X`）與 `DOI / PMID`。

### Step 3：規劃敘事架構（文字 + 表格 + 論文原圖 + 互動元素）
依目標受眾（一般民眾衛教 vs. 醫師／跨科教學）規劃 **10–14 頁**架構：
- **封面頁**：主題、副標、4 大章節導覽卡片（互動 HTML 可點擊跳轉）。
- **核心概念與機制頁**：以「生活白話比喻」解讀論文原圖（每頁 1 張高價值原圖 + 精煉重點卡片）。
- **結構化比較表（至少 2–3 張）**：整理關鍵診斷工具比較、分期切點表、風險因子或臨床限制表。
- **互動元件（HTML 版必備）**：
  - 所有論文原圖支援 **點擊放大 Lightbox**（方便看清細部座標與腦區）。
  - 至少設計 **1 個主題專屬互動模組**（例如：數值量尺滑桿如 Centiloid 模擬器、分期切換器）＋ **1 頁互動情境小測驗（3 題即時解析）**。
  - 內建鍵盤導覽（`←`/`→`/`Space`）、目錄總覽（`G`）、講者講稿抽屜（`N`）、列印／匯出 PDF 按鈕。
- **總結與完整出處頁**：4 句話重點卡片 ＋ 雙欄完整期刊文獻清單（標明各篇使用的 `Fig.` 編號與 `DOI`）。

### Step 4：產出指定格式（預設附繁體中文自然語音，合適時一併輸出 1080p MP4）
依使用者需求產出（預設輸出至當前專案工作區）：
1. **有聲互動式 HTML 簡報（預設必做）**：
   - 檔案：`<topic-slug>/index.html` + `assets/figures/*.png` + `assets/audio/slide_XX.mp3`（離線雙擊即可在瀏覽器開啟）。
   - **每頁自然語音導覽（預設啟用）**：使用 `uv run --with edge-tts`（台灣繁體中文女聲 `zh-TW-HsiaoChenNeural`，語速 `-4%`，或依需求改男聲 `zh-TW-YunJheNeural`）為每一頁生成口語旁白 `assets/audio/slide_XX.mp3` 與字幕 `slide_XX.srt`。
   - **HTML 內建語音控制列**：提供「🔊 播放／暫停語音（快捷鍵 `P`）」、「自動連播下一頁（Auto-play）」、「語速切換（0.9x / 1.0x / 1.25x）」與同步講稿抽屜（`N`），換頁自動切換對應音檔。
2. **1080p 有聲衛教影片（合適或使用者要求時一併輸出 `.mp4` + `.srt`）**：
   - 直接復用步驟 1 已生成的各頁 `slide_XX.mp3` 與 `slide_XX.srt`。
   - 使用 Chrome headless（`--headless=new --virtual-time-budget=1200 --window-size=1920,1080`）將各頁 HTML（自動隱藏互動控制列）渲染為 1920×1080 PNG。
   - 使用 `ffmpeg` 合成 1920×1080 H.264 + AAC 192k + 淡入淡出轉場 + 內嵌 `mov_text` 繁體中文字幕軌之 `.mp4`，並另存獨立 `.srt` 字幕檔。
   - **封面第一幀規範（徹底消除 macOS QuickTime / Finder 黑屏）**：
     - 第 1 頁（`idx == 1`）**禁止**使用從黑畫面淡入（不加 `fade=t=in`），僅自第 2 頁起套用淡入轉場。
     - 編碼與合併時強制使用 `-bf 0`（關閉 B-frame 避免負 DTS）、`-vf "setpts=PTS-STARTPTS"`、`-af "asetpts=PTS-STARTPTS"`、`-use_editlist 0` 與 `-movflags +faststart`，並以 `ffprobe` 驗證視訊與音訊軌皆為 **`start_pts=0`、`start_time=0.000000`、`dts_time=0.000000`**，確保 QuickTime Player、Finder 縮圖與 YouTube 在 `t=0` 瞬間即顯示第 1 張投影片封面。
3. **PowerPoint 簡報（若需要 `.pptx`）**：使用 `uv run --with python-pptx --with pillow` 生成 16:9 簡報，鎖定圖片原始長寬比並執行邊界／文字溢位自動稽核。

### Step 5：品質檢查與出處清單
1. 使用 headless Chrome 對互動式 HTML 進行實際渲染截圖，並用 `read_file` 抽檢封面、原圖頁、互動元件頁與結尾出處頁，確認無破版、無溢位、無圖片變形。
2. 清理暫存原始頁面截圖（`assets/raw/` 或 `segments/`），保持專案目錄整潔。
3. 產出 `圖片來源與文獻出處清單.md`（含原圖對照表、完整文獻與 CC-BY 授權提醒）。

### Step 6：交付與 Obsidian 同步確認
1. 提供所有產出檔案的 clickable `file://` 連結與頁面總覽。
2. 依 `OB/AGENTS.md` 展示擬寫入 `~/GITHUB/OB/Research/Neurology/syntheses/<topic>_<YYYY-MM-DD>.md` 的摘要內容（標註日期、專案、來源筆記），**等使用者確認後才寫入**。

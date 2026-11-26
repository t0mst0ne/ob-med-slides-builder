# ob-med-slides-builder

從 Obsidian 神經醫學知識庫（`notes/` 與 `sources/` 原文 PDF）出發，針對指定醫學／衛教主題，自動製作**「零合成圖、全採用國際期刊論文原圖且每頁附出處與 DOI」**的：

- **有聲互動式 HTML 簡報**（內建繁體中文自然語音播放器、圖片點擊放大 Lightbox、互動模組／小測驗、講稿抽屜與 PDF 列印）
- **1080p Full HD 有聲衛教影片**（`.mp4` + `.srt` 字幕檔）
- **PowerPoint 投影片**（`.pptx`，含幾何與文字溢位自動稽核）

## 安裝方式（Antigravity Global Skill）

```bash
git clone https://github.com/t0mst0ne/ob-med-slides-builder.git ~/.gemini/config/skills/ob-med-slides-builder
```

## 環境需求

- [uv](https://docs.astral.sh/uv/)（自動按需執行 `pymupdf`、`edge-tts`、`python-pptx`、`pillow`，不污染系統 Python）
- `ffmpeg` / `ffprobe`（合成 1080p MP4 影片與字幕軌）
- Google Chrome（headless 渲染 1920×1080 簡報畫面與品質抽檢）

## 使用方式

在 Antigravity 對話中直接指定主題呼叫：

> 「用 `ob-med-slides-builder` skill，幫我做『Amyloid PET 在 AD 診斷的價值』有聲互動式 HTML 簡報，合適的話也輸出 1080p MP4。」

## 內附腳本

- `scripts/extract_pdf_figures.py`：檢視 PDF 圖號座標、渲染頁預覽，並以 300 DPI 精準裁切原始期刊圖表。

```bash
uv run --with pymupdf python3 scripts/extract_pdf_figures.py inspect <paper.pdf>
uv run --with pymupdf python3 scripts/extract_pdf_figures.py page <paper.pdf> <page_num> <preview.png>
uv run --with pymupdf python3 scripts/extract_pdf_figures.py crop <paper.pdf> <page_num> <x0,y0,x1,y1> <figure.png>
```

## 檔案結構

```text
ob-med-slides-builder/
├── SKILL.md
├── README.md
└── scripts/
    └── extract_pdf_figures.py
```

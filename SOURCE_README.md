# RoboMaster × GOODSMILE RACING（賽車初音）周邊視覺素材庫、高清分層 PSD 與設計工具鏈總覽

本專案整合 **GOODSMILE RACING / Racing Miku（2010–2025）** 視覺色彩檔案、**高清重建非破壞性 Photoshop 分層立繪**、GSR 官方賽車服與 AVIREX 團隊制服、Pinterest 元素參考圖庫、以及專為 **RoboMaster × GSR 戰隊周邊設計與打樣** 建置之標準化色票、300 DPI 範本、精準向量刀模與本機 MCP 自動化工具鏈。

---

## 目錄架構（`00` – `08`）

### 0. [`00_Raw_Source_Rmiku2025/`](00_Raw_Source_Rmiku2025/) — 2025 原始立繪備份歸檔（14 張）
- 集中收納原先散落於根目錄之全套 14 張 `Rmiku2025_*.jpg`（`01`、`02`、`03`、`04`、`06`、`c01`、`rd0`–`rd7`），搬移前後已逐一驗證檔案大小與 SHA-256 100% 一致。
- [PATH_MIGRATION_NOTE.md](00_Raw_Source_Rmiku2025/PATH_MIGRATION_NOTE.md)：原始路徑搬移紀錄與完整 SHA-256 校驗清單。
- *印前設計建議優先使用 `03_PS_Layered_Costumes/` 中之高清重建分層 PSD 與 `HD_Originals/` 原畫。*

### 1. [`01_Video_16Years_ThemeColors/`](01_Video_16Years_ThemeColors/) — 15 週年紀念影片歷年主題色（2010–2025）
- [RacingMiku_2010_2025_ThemeColors_Poster.png](01_Video_16Years_ThemeColors/RacingMiku_2010_2025_ThemeColors_Poster.png)：16 屆主視覺縮圖與簽名色板總覽海報。
- [RacingMiku_2010_2025_ThemeColors.md](01_Video_16Years_ThemeColors/RacingMiku_2010_2025_ThemeColors.md)：2010–2025 歷年畫師、主題風格與 HEX 色板對照表。
- [all_16years_theme_colors.json](01_Video_16Years_ThemeColors/all_16years_theme_colors.json)：每屆背景主色、高飽和主題色與全幀量化色板 JSON。

### 2. [`02_Recent4Years_ColorArchive/`](02_Recent4Years_ColorArchive/) — 近 4 年（2022–2025）配色獨立檔案與特徵分析
- [Recent_4Years_Features_And_Palettes.md](02_Recent4Years_ColorArchive/Recent_4Years_Features_And_Palettes.md) & [recent_4years_palettes.json](02_Recent4Years_ColorArchive/recent_4years_palettes.json)：近 4 年色彩特徵與 RGB/HEX/HSV 分析。
- `2022/`、`2023/`、`2024/`、`2025/` 各年子目錄，均含 1080p `Keyframe.png`、`ColorCard.png`、`Colors.json`、`Swatches.aco`、`Palette.gpl`、`Palette.css`。

### 3. [`03_PS_Layered_Costumes/`](03_PS_Layered_Costumes/) — 高清重建 Adobe Photoshop 分層 PSD 與服裝物品拆解（21 份）
- **全面高清重建成果**：詳見 [Cutout_Rebuild_Report.md](03_PS_Layered_Costumes/Cutout_Rebuild_Report.md) 與 21 合 1 驗收總覽圖 [ALL_21_Cutouts_QA_Overview.png](03_PS_Layered_Costumes/qa_proofs/ALL_21_Cutouts_QA_Overview.png)。
- **21 份高清分層 `.psd`**（總計約 1.16 GB，解析度 `1131×1600` 至 `2580×2976` / `2313×3178` / `2296×3284` px）：
  - 歷屆主視覺 7 份：`RacingMiku_2016_KV.psd`、`2018_KV.psd`、`2020_KV.psd`、`2022_KV.psd`–`2025_KV.psd`。
  - 2025 全套立繪 14 份：`Rmiku2025_01.psd`–`Rmiku2025_rd7.psd`（其中 `Rmiku2025_06.psd` 保留官方無損原生透明 Alpha 通道）。
  - 統一非破壞性圖層架構：`Costume_Parts/`（4–6 個貼合輪廓之非破壞性圖層遮罩，零矩形硬切與零背景滲漏）→ `Character_Full_Cutout`（色彩去污零白邊人物遮罩）→ `Background_Extracted`（精準反向遮罩）→ `Original_HD`（鎖定高清原圖參考）。
- **`HD_Originals/`**：21 份經視覺比對驗證之高清原畫與來源清單 [hd_sources_manifest.json](03_PS_Layered_Costumes/HD_Originals/hd_sources_manifest.json)。
- **`masks/` & `qa_proofs/`**：21 組 8-bit 灰階遮罩與 21 張四格視覺 QA 驗收圖（原圖 / 透明棋盤 / 洋紅 `#FF00FF` 檢錯底 / 彩色部位疊加）。
- [Costume_Style_And_Items_Catalog.md](03_PS_Layered_Costumes/Costume_Style_And_Items_Catalog.md)、[layer_manifest.json](03_PS_Layered_Costumes/layer_manifest.json)、[manifest_es3.txt](03_PS_Layered_Costumes/manifest_es3.txt)、[ps_batch_rebuild_log.txt](03_PS_Layered_Costumes/ps_batch_rebuild_log.txt)。

### 4. [`04_GSR_Official_Racing_Suits/`](04_GSR_Official_Racing_Suits/) — GSR 車隊官方賽車服、AVIREX 隊服與應援服（35 張）
- [GSR_Official_Suits_And_Teamwear_Catalog.md](04_GSR_Official_Racing_Suits/GSR_Official_Suits_And_Teamwear_Catalog.md)：車手 FIA 阻燃賽車服（GruppeM / EQUUS / adidas）、AVIREX 聯名車隊制服、AMG GT3 塗裝與 Racing Miku Supporters 官方應援服拆解（2016–2026）。

### 5. [`05_2016_2018_2020_ColorArchive/`](05_2016_2018_2020_ColorArchive/) — 2016 / 2018 / 2020 經典年份配色檔案
- [2016_2018_2020_Features_And_Palettes.md](05_2016_2018_2020_ColorArchive/2016_2018_2020_Features_And_Palettes.md) & [2016_2018_2020_palettes.json](05_2016_2018_2020_ColorArchive/2016_2018_2020_palettes.json)。
- `2016/`、`2018/`、`2020/` 各年獨立子目錄（含 Keyframe、ColorCard、Colors.json、`.aco`、`.gpl`、`.css`）。

### 6. [`06_Pinterest_Element_References/`](06_Pinterest_Element_References/) — 服裝與賽車服元素 Pinterest 參考圖庫（10 類 × 20 張 = 200 張）
- [Pinterest_Element_References_Catalog.md](06_Pinterest_Element_References/Pinterest_Element_References_Catalog.md) & [pinterest_references.json](06_Pinterest_Element_References/pinterest_references.json)。
- `contact_sheets/`：10 張 5×4 視覺縮圖拼圖。
- `01_Cropped_Racing_Jacket/` ～ `10_PitCrew_AVIREX_Teamwear/`：200 張分類參考圖（已透過 `07_Merch_Design_Prep/asset_inventory.json` 完成全量品質審核：187 張高解析可用、13 張 `<400px` 標記低解析排除、0 組重複雜湊）。

### 7. [`07_Merch_Design_Prep/`](07_Merch_Design_Prep/) — RoboMaster × GSR 周邊設計規範、整合色票與 300 DPI PSD 範本
- **全庫結構化索引**：[asset_inventory.json](07_Merch_Design_Prep/asset_inventory.json)（索引目錄 `00`–`06` 共 533 個檔案之尺寸 W×H、SHA-256、年份、標籤與 Pinterest 品質審核旗標）。
- **整合主色票系統**（融合 `01`/`02`/`05` 歷代賽車初音＋GSR 官方＋RoboMaster 紅藍陣營與賽場碳黑，共 6 組 76 色 / 53 枚精選主色票）：
  - [master_palettes.json](07_Merch_Design_Prep/master_palettes.json)（含 HEX / RGB / 印刷近似 CMYK 與用途說明）
  - [RoboMaster_GSR_Master.aco](07_Merch_Design_Prep/RoboMaster_GSR_Master.aco)（Adobe Photoshop v1+v2 二進位色票）
  - [RoboMaster_GSR_Master.gpl](07_Merch_Design_Prep/RoboMaster_GSR_Master.gpl)（GIMP / CLIP STUDIO PAINT 色票）
  - [RoboMaster_GSR_Master.css](07_Merch_Design_Prep/RoboMaster_GSR_Master.css)（CSS 變數表）
  - [design_tokens_w3c.json](07_Merch_Design_Prep/design_tokens_w3c.json)（W3C Design Tokens 格式，支援 Figma Tokens Studio 與網頁同步）
- **設計簡報與嚴選參考**：
  - [Merch_Design_Brief_And_Specs.md](07_Merch_Design_Prep/Merch_Design_Brief_And_Specs.md)：全品項周邊 300 DPI 精準毫米/像素規格表（吧唧 58/75mm、壓克力立牌 150mm & 掛件 60mm 白墨/刀模規則、桌墊 900×400 / 800×300、AVIREX 隊服 DTF/刺繡規範、機器人裝甲貼紙、隊旗/掛布/海報、Pit Pass & 掛繩）與 GSR × RoboMaster 視覺融合指南。
  - [Curated_Merch_References.md](07_Merch_Design_Prep/Curated_Merch_References.md)：各周邊 SKU 嚴選高清素材對照表（跨 `03`/`04`/`06` 與 HUD 參考）。
- **`templates/`**（透過本機 `photoshop-mcp` 即時產製並通過 300 DPI 印前檢核之 4 套 Starter PSD 範本與 PNG 預覽）：
  - [Template_Badge_58mm_300dpi.psd](07_Merch_Design_Prep/templates/Template_Badge_58mm_300dpi.psd)（[PNG](07_Merch_Design_Prep/templates/Template_Badge_58mm_300dpi.png)）— 827×827 px
  - [Template_AcrylicStandee_150mm_300dpi.psd](07_Merch_Design_Prep/templates/Template_AcrylicStandee_150mm_300dpi.psd)（[PNG](07_Merch_Design_Prep/templates/Template_AcrylicStandee_150mm_300dpi.png)）— 1299×1890 px（含 `CUTLINE`、`WHITE_INK` 透明底）
  - [Template_Mousepad_900x400_300dpi.psd](07_Merch_Design_Prep/templates/Template_Mousepad_900x400_300dpi.psd)（[PNG](07_Merch_Design_Prep/templates/Template_Mousepad_900x400_300dpi.png)）— 10748×4843 px
  - [Template_PitPass_90x130_300dpi.psd](07_Merch_Design_Prep/templates/Template_PitPass_90x130_300dpi.psd)（[PNG](07_Merch_Design_Prep/templates/Template_PitPass_90x130_300dpi.png)）— 1134×1606 px

### 8. [`08_Tools_And_MCP/`](08_Tools_And_MCP/) — 設計工具鏈整合指南、向量刀模與多客戶端 MCP 設定
- [Toolchain_Integration_Guide.md](08_Tools_And_MCP/Toolchain_Integration_Guide.md)：完整繁體中文工具鏈架構與操作手冊（涵蓋 Photoshop 2025 MCP、Merch-Tools MCP、CLIP STUDIO PAINT 1.5 `.clip` ↔ `.psd` 往返規範、Figma MCP 與 W3C Tokens 匯入、`web-access` Chrome CDP 9222 / Proxy 3456 Pinterest 採集流、Gemini API 概念發想與工廠交付檢核清單）。
- **`dielines/`**：7 份毫米級精準向量 SVG 刀模（含出血/裁切/安全區圖層）：
  - [dieline_badge_58mm.svg](08_Tools_And_MCP/dielines/dieline_badge_58mm.svg) · [dieline_badge_75mm.svg](08_Tools_And_MCP/dielines/dieline_badge_75mm.svg) · [dieline_standee_150mm.svg](08_Tools_And_MCP/dielines/dieline_standee_150mm.svg) · [dieline_keychain_60mm.svg](08_Tools_And_MCP/dielines/dieline_keychain_60mm.svg) · [dieline_mousepad_900x400.svg](08_Tools_And_MCP/dielines/dieline_mousepad_900x400.svg) · [dieline_pit_pass_90x130.svg](08_Tools_And_MCP/dielines/dieline_pit_pass_90x130.svg) · [dieline_sticker_sheet_a5.svg](08_Tools_And_MCP/dielines/dieline_sticker_sheet_a5.svg)
- **`mcp_client_configs/`**：Antigravity / Claude Code / Codex MCP 設定範本與冪等同步腳本（[sync_mcp_clients.ps1](08_Tools_And_MCP/mcp_client_configs/sync_mcp_clients.ps1)、[antigravity_mcp_config.snippet.json](08_Tools_And_MCP/mcp_client_configs/antigravity_mcp_config.snippet.json)、[claude_code_mcp.snippet.json](08_Tools_And_MCP/mcp_client_configs/claude_code_mcp.snippet.json)、[codex_mcp.snippet.toml](08_Tools_And_MCP/mcp_client_configs/codex_mcp.snippet.toml)）。

---

## 關聯跨目錄視覺參考與本機 MCP 服務

- **HUD / 工業技術字體參考（保留於原路徑）**：`E:\DeathStranding-ui-study-README\`（`Amamiyaren-1/DeathStranding-ui-study` 介面研究與 35 份動態/靜態媒體），作為 RoboMaster **Pit Pass 工作證、機器人裝甲技術貼紙與工業警告標籤** 之細線引線與字體排版核心參考。
- **本機 MCP 伺服器（已註冊至 `C:\Users\Administrator\.gemini\config\mcp_config.json`，與 `magpie` 並存）**：
  - `photoshop`（18 項工具）：`C:\Users\Administrator\.gemini\mcp-servers\photoshop-mcp\server.py`（驅動 `D:\zhuo\Adobe Photoshop 2025\Photoshop.exe`）
  - `merch-tools`（7 項工具）：`C:\Users\Administrator\.gemini\mcp-servers\merch-tools-mcp\server.py`（素材檢索、色票匯出、SVG 刀模、300 DPI 印前預檢、情緒板拼圖、一鍵開啟 CLIP STUDIO PAINT 1.5）

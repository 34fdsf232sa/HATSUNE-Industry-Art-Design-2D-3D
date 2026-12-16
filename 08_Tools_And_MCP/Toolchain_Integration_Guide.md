# RoboMaster × GOODSMILE RACING（Racing Miku）周邊設計工具鏈整合指南

本指南為 `E:\RoboMaster-GoodSmilingRacing-image` 專案的完整工具鏈架構與實戰作業手冊，整合本機 **Adobe Photoshop 2025 MCP**、**Merch-Tools MCP**、**CLIP STUDIO PAINT 1.5**、**Chrome CDP (`web-access`) Pinterest 素材管線**、**Figma MCP / Design Tokens** 與 **Gemini API 概念輔助工作流**，實現從素材檢索、情緒版建立、插畫編修、自動化排版套版到印刷廠印前檢核（Preflight）的一條龍流程。

---

## 1. 整體工具鏈架構圖

```mermaid
flowchart TD
    subgraph DATA["1. 資產與參考資料層 (Local Assets)"]
        A1["00..06 圖像與配色資產庫<br/>(03_PS_Layered_Costumes 高畫質去背PSD)"]
        A2["07_Merch_Design_Prep<br/>asset_inventory.json / master_palettes.json<br/>ACO / GPL / CSS / design_tokens_w3c.json"]
        A3["E:\DeathStranding-ui-study-README<br/>工業級 HUD / 技術字體 / 警告標籤參考"]
        A4["web-access (Chrome CDP 9222<br/>+ Proxy http://127.0.0.1:3456)<br/>Pinterest 已登入工作階段補圖"]
        A4 --> A1
    end

    subgraph MCP["2. 本地 MCP 伺服器層 (Python 3.14 Stdio FastMCP)"]
        M1["merch-tools MCP<br/>素材檢索 / 色票匯出 / SVG 刀模<br/>印前檢查 / 情緒版 / 呼叫 CSP"]
        M2["photoshop MCP<br/>COM 自動化 / 300 DPI 套版<br/>UTF-8 中文文字 / 智慧型物件 / QA"]
        M3["magpie Hub<br/>http://127.0.0.1:3425/mcp/magpie/hub/agy"]
    end

    subgraph CLIENTS["3. AI 代理客戶端 (Synced Configs)"]
        C1["Antigravity<br/>.gemini\config\mcp_config.json"]
        C2["Claude Code<br/>.claude.json"]
        C3["Codex<br/>.codex\config.toml"]
    end

    subgraph LOCAL_APPS["4. 本機設計軟體與生成管線"]
        L1["Adobe Photoshop 2025<br/>D:\zhuo\Adobe Photoshop 2025\Photoshop.exe"]
        L2["CLIP STUDIO PAINT 1.5<br/>CLIPStudioPaint.exe (.clip <-> .psd)"]
        L3["Gemini API / Image Generator<br/>背景碳纖紋理 / 塗鴉潑漆素材輔助"]
    end

    subgraph CLOUD["5. 雲端協作與設計系統 (Plugins)"]
        CL1["Figma MCP (待 OAuth 登入)<br/>匯入 design_tokens_w3c.json + SVG 刀模"]
        CL2["Mobbin / Google Drive / Canva MCP<br/>版型靈感 / 雲端校稿 / 社群宣傳海報"]
    end

    subgraph OUTPUT["6. 印刷廠交付輸出 (Print Factory Handoff)"]
        O1["07_Merch_Design_Prep\templates\<br/>300 DPI 分層 PSD + PNG 預覽"]
        O2["08_Tools_And_MCP\dielines\<br/>7 款 mm 精度向量 SVG 刀模"]
        O3["工廠壓縮交付包<br/>PSD/TIFF/PDF + CUTLINE + WHITE_INK + Preflight 報告"]
    end

    A1 & A2 & A3 --> M1
    M1 & M2 & M3 <--> C1
    M1 & M2 -. "sync_mcp_clients.ps1" .-> C2 & C3
    M2 <--> L1
    M1 --> L2
    L2 <-->|"PSD 雙向往返 (300 DPI / sRGB)"| L1
    L3 -->|"輔助背景紋理 (非角色本體)"| L1
    A2 & O2 --> CL1
    CL1 <--> C1
    L1 --> O1
    M1 --> O2
    O1 & O2 -->|"merch_preflight_check PASS"| O3
```

---

## 2. 本機環境與已驗證路徑總表

所有以下路徑皆已於本機（Windows + PowerShell）實際驗證存在：

| 元件 | 用途 | 本機已驗證路徑 |
| --- | --- | --- |
| **Python 執行環境** | 執行所有本地 stdio FastMCP 伺服器（已安裝 `mcp`, `PIL`, `numpy`, `pywin32`） | `C:\Python314\python.exe` |
| **Adobe Photoshop 2025** | COM 自動化排版、智慧型物件、CMYK/300 DPI 匯出（ProgID: `Photoshop.Application`） | `D:\zhuo\Adobe Photoshop 2025\Photoshop.exe` |
| **CLIP STUDIO PAINT 1.5** | 二次元線稿修補、`.clip` 繪製、去背精修與 `.psd` 往返 | `D:\zhuo\CLIP STUDIO 1.5\CLIP STUDIO 1.5\CLIP STUDIO PAINT\CLIPStudioPaint.exe` |
| **CLIP STUDIO 啟動器** | 素材管理與環境設定 | `D:\zhuo\CLIP STUDIO 1.5\CLIP STUDIO 1.5\CLIP STUDIO\CLIPStudio.exe` |
| **FFmpeg** | 影片關鍵幀擷取與媒體轉檔 | `C:\Users\Administrator\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe` |
| **Photoshop MCP 伺服器** | Photoshop 2025 COM stdio MCP | `C:\Users\Administrator\.gemini\mcp-servers\photoshop-mcp\server.py` |
| **Merch-Tools MCP 伺服器** | 非 PS 周邊設計工具鏈 stdio MCP | `C:\Users\Administrator\.gemini\mcp-servers\merch-tools-mcp\server.py` |
| **Antigravity MCP 設定** | 主控設定檔（保留 `magpie`，已合併 `photoshop` 與 `merch-tools`） | `C:\Users\Administrator\.gemini\config\mcp_config.json` |
| **Claude Code 設定** | 可透過 `sync_mcp_clients.ps1` 同步 | `C:\Users\Administrator\.claude.json` |
| **Codex 設定** | 可透過 `sync_mcp_clients.ps1` 同步 | `C:\Users\Administrator\.codex\config.toml` |
| **專案資產根目錄** | 00..08 完整資產、模板與工具 | `E:\RoboMaster-GoodSmilingRacing-image` |
| **HUD / 技術字體參考庫** | Death Stranding UI 研究（README + 35 檔案，保留原位供交叉參照） | `E:\DeathStranding-ui-study-README\` |

---

## 3. 本地 MCP 伺服器與跨客戶端同步

### 3.1 `merch-tools` MCP（非 Photoshop 設計工作流）

- **原始碼位置**：`C:\Users\Administrator\.gemini\mcp-servers\merch-tools-mcp\server.py`
- **自動化煙霧測試**：
  ```powershell
  C:\Python314\python.exe C:\Users\Administrator\.gemini\mcp-servers\merch-tools-mcp\test_smoke.py
  ```
- **提供的 7 項工具**：
  1. `merch_search_assets`：依 `category`、`year`、`min_resolution`、`keyword`、`exclude_low_res`、`exclude_duplicates` 查詢 `07_Merch_Design_Prep\asset_inventory.json`，預設以高解析度優先排序。
  2. `merch_list_palettes`：讀取 `07_Merch_Design_Prep\master_palettes.json`（涵蓋 `robomaster_gsr_fusion`、`robomaster_accents`、`gsr_team_official`、`racing_miku_recent_4years`、`racing_miku_classic_archive`、`racing_miku_16years_timeline` 與 `master_swatches`）。
  3. `merch_export_palette`：將任一色群（或 `master`/`all`）即時匯出為 `.aco`（Photoshop 二進位 v1+v2 含名稱）、`.gpl`（GIMP/CSP）、`.css` 變數或 Figma W3C `design_tokens.json`。
  4. `merch_generate_dieline_svg`：產生真實毫米（`mm`）比例之向量 SVG 刀模，分層包含 `BLEED_AREA`（洋紅虛線）、`TRIM_LINE`（紅實線）、`SAFE_AREA`（綠虛線）、`WHITE_INK_GUIDE`（壓克力白墨參考）、`SPECIAL_FEATURES`（吊飾孔/立牌插槽/證件卡掛繩孔/貼紙半斷刀線）與 `DIMENSIONS_AND_SPECS`。
  5. `merch_preflight_check`：印前體檢，支援 **PNG / JPG / TIFF / PSD**（內建純 Python Adobe PSD 標頭與 `8BIM 0x03ED ResolutionInfo` 解析器，不依賴外部套件即可讀取 PSD 精準 DPI 與色彩模式），檢查項目涵蓋：目標尺寸有效 DPI（>= 300 DPI）、長寬比誤差、出血邊緣覆蓋率、透明背景/Alpha 檢查與色彩統計，回傳 `PASS` / `WARN` / `FAIL`。
  6. `merch_build_moodboard`：將挑選出的素材與指定配色（如 `palette_name="robomaster_gsr_fusion"`）合成為高對比暗色工作室風格的情緒版（Contact Sheet PNG），附帶每張圖片檔名、原始像素尺寸與底部色票條。
  7. `merch_open_in_csp`：檢查本機 CLIP STUDIO PAINT 狀態（`check_only=True`），或以獨立背景程序（不干擾 MCP stdio）直接開啟 `.psd` / `.clip` / `.png`。

### 3.2 `photoshop` MCP（Adobe Photoshop 2025 COM 自動化）

- **原始碼位置**：`C:\Users\Administrator\.gemini\mcp-servers\photoshop-mcp\server.py`
- **核心能力**：啟動/檢查 Photoshop 2025、建立 300 DPI 周邊起始模板（`ps_create_merch_template`）、安全寫入 UTF-8 繁簡中文文字層（自動透過暫存檔與 `UnitValue(n*72/doc.resolution, "pt")` 處理 300 DPI 字級）、置入與替換智慧型物件（Smart Object）、載入 `.aco` 色票（`07_Merch_Design_Prep\RoboMaster_GSR_Master.aco`）、批次匯出 PNG/JPG/TIFF/PDF 與執行圖層邊界 QA。
- **單實例注意事項**：Windows 本機 Photoshop 2025 為單一桌面 COM 實例，避免同時從兩個代理發送並行 COM 指令。

### 3.3 預生成精密 SVG 刀模清單（`08_Tools_And_MCP\dielines\`）

所有 7 款刀模皆由 `merch-tools-mcp` 生成並通過 XML 結構驗證，可直接拖入 **Photoshop 2025**、**Illustrator** 或 **Figma** 對齊 1:1 實體尺寸：

| 刀模檔案 | 成品尺寸 (Trim) | 出血 (Bleed) | 畫布總尺寸 (mm) | 300 DPI 畫布像素 | 特殊工藝標記 |
| --- | --- | --- | --- | --- | --- |
| `dieline_badge_58mm.svg` | Ø 58 mm | +6 mm 包邊 | 70 × 70 mm | 827 × 827 px | 安全區 Ø 52 mm + 圓心十字線 |
| `dieline_badge_75mm.svg` | Ø 75 mm | +6 mm 包邊 | 87 × 87 mm | 1028 × 1028 px | 安全區 Ø 69 mm + 圓心十字線 |
| `dieline_standee_150mm.svg` | 100 × 150 mm | +5 mm | 110 × 160 mm | 1299 × 1890 px | `WHITE_INK_GUIDE` + 底部 18×4 mm 插榫（配 3mm 底座插槽） |
| `dieline_keychain_60mm.svg` | 60 × 60 mm | +3 mm | 66 × 66 mm | 780 × 780 px | `WHITE_INK_GUIDE` + 頂部 Ø 3.5 mm 鑰匙環打孔耳 |
| `dieline_mousepad_900x400.svg` | 900 × 400 mm (R12) | +10 mm 鎖邊 | 920 × 420 mm | 10866 × 4961 px | 15 mm 鎖邊安全距（大尺幅最低可接受 150 DPI） |
| `dieline_pit_pass_90x130.svg` | 90 × 130 mm (R4) | +3 mm | 96 × 136 mm | 1134 × 1606 px | 頂部距上緣 10 mm 處 15×4 mm 掛繩孔槽 + 避讓區 |
| `dieline_sticker_sheet_a5.svg` | 148 × 210 mm (A5) | +3 mm | 154 × 216 mm | 1819 × 2551 px | 內含標頭橫幅、角色框、3 枚 Ø40 mm 圓貼與戰隊編號條半斷刀線 |

### 3.4 跨代理客戶端 MCP 同步（Antigravity / Claude Code / Codex）

設定片段與同步腳本位於 `E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\mcp_client_configs\`：

- `antigravity_mcp_config.snippet.json`（Antigravity 參考片段）
- `claude_code_mcp.snippet.json`（Claude Code `.claude.json` 參考片段）
- `codex_mcp.snippet.toml`（Codex `.codex\config.toml` 參考片段）
- `sync_mcp_clients.ps1`（冪等同步腳本，寫入前自動建立 `.bak.yyyyMMdd_HHmmss` 備份並驗證 JSON/TOML 語法，絕不覆蓋既有的 `magpie` 或 `node_repl`）

```powershell
# 1. 先預覽將同步的項目（不寫入任何檔案）
& "E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\mcp_client_configs\sync_mcp_clients.ps1" -Target All -DryRun

# 2. 同步至 Claude Code 與 Codex（或 -Target All 一次同步三端）
& "E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\mcp_client_configs\sync_mcp_clients.ps1" -Target Claude
& "E:\RoboMaster-GoodSmilingRacing-image\08_Tools_And_MCP\mcp_client_configs\sync_mcp_clients.ps1" -Target Codex
```

---

## 4. CLIP STUDIO PAINT 1.5（`.clip` ↔ `.psd`）雙向往返規範

針對需要手繪筆刷、修補賽車初音頭髮細節、自繪 RoboMaster 機甲塗鴉或精修去背邊緣的環節，建議採用 **CLIP STUDIO PAINT（CSP）繪製 → Photoshop 2025 排版套版** 的往返工作流：

### 4.1 快速開啟方式

透過 `merch-tools` MCP 直接開啟（或使用命令行）：
- **MCP 呼叫**：`merch_open_in_csp(file_path="E:\\RoboMaster-GoodSmilingRacing-image\\07_Merch_Design_Prep\\templates\\Template_AcrylicStandee_150mm_300dpi.psd")`
- **手動路徑**：`D:\zhuo\CLIP STUDIO 1.5\CLIP STUDIO 1.5\CLIP STUDIO PAINT\CLIPStudioPaint.exe`

### 4.2 `.clip` ↔ `.psd` 無損往返規則（必讀）

| 檢查項目 | 建議規範 | 原因與避坑提醒 |
| --- | --- | --- |
| **原始工作檔保存** | 一律先存一份 `.clip` 主檔（保留向量線稿、對稱尺規、3D 素體） | 匯出 `.psd` 時 CSP 專屬向量圖層與網點屬性會自動點陣化 |
| **解析度與色彩模式** | **300 DPI / RGB 8-bit / sRGB IEC61966-2.1** | 與 Photoshop 2025 模板及 `merch_preflight_check` 保持一致；勿在 CSP 內轉 CMYK（留待 PS 最終轉換） |
| **圖層結構對應** | 保留資料夾層級：`ART_CHARACTER`、`ART_BG`、`WHITE_INK`、`CUTLINE` | 避免使用 CSP 特有混合模式（如「加亮（發光）」在 PSD 會降級為「線性加亮」產生色偏，建議改用「濾色 Screen」或「覆蓋 Overlay」） |
| **剪裁遮色片（Clipping Mask）** | 單層剪裁可安全轉為 PS 剪裁遮色片；避免資料夾套資料夾多層複雜特效 | PSD 匯入後於 Photoshop 確認光暈效果無偏移 |
| **色票同步** | 在 CSP「色板」視窗匯入 `07_Merch_Design_Prep\RoboMaster_GSR_Master.aco`（或 `.gpl`） | 確保 CSP 補色與 PS/Figma 使用同一套 RoboMaster × GSR 主色表 |
| **匯出給 Photoshop 的步驟** | `檔案` → `另存複製` → `.psd (Photoshop 文件)` → 勾選「保留圖層」與「內嵌 ICC 描述檔」 | 回到 Photoshop 後用 `ps_replace_smart_object` 置入套版模板，完全不破壞原本的刀模與文字排版 |

---

## 5. Figma MCP 與 Design Tokens 同步流程

Antigravity 已預先安裝 **Figma** 與 **Mobbin** 插件，但目前尚未完成個人帳號 OAuth 授權登入。

### 5.1 完成插件登入（使用者一次性操作）

1. 開啟 Antigravity 側邊欄 **Plugins Manager（插件管理）**。
2. 找到 **Figma** 插件並點擊 **Sign in / Connect** 完成 OAuth 授權（如需搜尋 UI 靈感或同步雲端檔案，亦可同步登入 **Mobbin** 與 **Google Drive**）。
3. **選配 Canva MCP**：若團隊需要快速套版製作社群宣傳圖、抽獎海報或 B 站/小紅書封面，可於 Agent Marketplace 搜尋 `canva` 安裝官方 Canva 插件。

### 5.2 匯入 W3C Design Tokens 至 Figma

專案已於 `07_Merch_Design_Prep\design_tokens_w3c.json` 準備好標準 W3C Design Tokens（若需單獨匯出特定色組，可呼叫 `merch_export_palette(palette_name="robomaster_gsr_fusion", format="w3c", output_path="...")`）：

1. 在 Figma 安裝社群插件 **Tokens Studio for Figma**（或使用支援 W3C DTCG JSON 的 Variables 匯入外掛）。
2. 選擇 **Load / Import JSON** → 載入 `E:\RoboMaster-GoodSmilingRacing-image\07_Merch_Design_Prep\design_tokens_w3c.json`。
3. 執行 **Push to Figma Variables**，即可在所有元件庫中直接套用 `robomaster-gsr-fusion`、`robomaster-accents`、`gsr-team-official` 等語意化色票。

### 5.3 Figma 結合本機刀模的推薦適用場景

- **最適合在 Figma 設計的品項**：賽道證件卡（`dieline_pit_pass_90x130.svg`）、工業風貼紙套組（`dieline_sticker_sheet_a5.svg`）、機器人裝甲編號/警告貼花（搭配 `E:\DeathStranding-ui-study-README\` HUD 風格）、電商商品詳情頁（Mockup 展示版面）。
- **往返方式**：將 `08_Tools_And_MCP\dielines\*.svg` 拖入 Figma 作為鎖定參考框 → 完成向量文字與 HUD 裝飾排版 → 匯出 SVG 或 4x PNG → 透過 `photoshop` MCP 置入 300 DPI PSD 模板與角色高畫質立繪合成。

---

## 6. 素材蒐集管線（`web-access` Chrome CDP + HUD 參考庫）

### 6.1 `web-access`（Chrome CDP 9222 + Proxy 3456）Pinterest 補圖流程

先前工作階段已透過 `web-access` 技能連線至本機已登入 Pinterest 的 Chrome 實例：
- **Chrome DevTools Protocol Port**：`9222`
- **本機 CDP Proxy**：`http://127.0.0.1:3456`
- **既有成果**：`06_Pinterest_Element_References\` 已收錄 200 張潮流元素參考（經 `asset_inventory.json` 稽核：187 張高畫質可用、13 張 `<400px` 已標記 `is_low_res`、0 重複雜湊）。
- **日常使用建議**：
  - 挑選參考圖時，直接呼叫 `merch_search_assets(category="06_Pinterest_Element_References", min_resolution=600, exclude_low_res=True, keyword="cyber")` 即可自動排除低畫質縮圖。
  - 若需針對新主題（例如「戰損機甲貼紙」、「透明 PVC 賽道掛牌」）補充靈感，請指示代理使用 `web-access` 透過既有 `127.0.0.1:3456` 代理抓取原圖至 `06_Pinterest_Element_References\`，再以 `merch_build_moodboard` 產出視覺提案板。

### 6.2 `E:\DeathStranding-ui-study-README\` 工業級 HUD 參考庫

- 位於 `E:\DeathStranding-ui-study-README\`（保留原位不移動），內含完整 `README.md` 與 35 份 UI 拆解檔案。
- **周邊落地應用**：
  - **Pit Pass 證件卡**：借鑑其細線框格（Hairline Grid）、微縮條碼（Micro-barcode）、座標數字（`LAT/LON`、`SECTOR 04`）與高對比黃/紅警示區塊。
  - **機器人裝甲貼花 / 貼紙組**：借鑑其模組編號（`RM-GSR-25 // UNIT-01`）、CAUTION 工業警告箭頭與幾何定位十字準星。

---

## 7. Gemini API / Image Generator 輔助設計工作流

Antigravity 已安裝 `gemini-api` 插件，適合用於 **非角色主體** 的周邊背景材質與概念發想：

1. **明確邊界（版權與畫質紅線）**：
   - ✅ **適合用 AI 輔助**：碳纖維斜紋底圖、賽道柏油與胎痕紋理、街頭霓虹潑漆筆觸、抽象幾何速度線背景、初期產品打樣情境概念圖（Mockup Concept）。
   - ❌ **嚴禁以 AI 重繪取代**：賽車初音角色本體、官方 GSR 贊助商標誌、RoboMaster 官方 Logo（一律取用 `03_PS_Layered_Costumes\` 的高畫質分層 PSD 與官方向量檔）。
2. **解析度與印前把關**：
   - 影像生成模型輸出的圖檔通常為 1K–2K（約 1024–2048 px）且無內嵌 300 DPI 中繼資料。
   - 若用於大面積品項（如 900×400 mm 滑鼠墊需 `10866 × 4961 px` @ 300 DPI 或 `5433 × 2480 px` @ 150 DPI），**務必** 僅將 AI 紋理作為疊加材質（Pattern/Texture Overlay）或先進行高倍無損升頻，並以 `merch_preflight_check` 驗證有效 DPI 達標後才可送印。

---

## 8. 端到端周邊製作標準 SOP 與印刷廠交付檢核表

### 8.1 六步驟實戰工作流

1. **檢索與選材**：`merch_search_assets` 篩選高畫質角色立繪、官方賽服與無低解析度標記的 Pinterest 參考。
2. **建立提案情緒版**：`merch_build_moodboard` 搭配 `palette_name="robomaster_gsr_fusion"` 輸出提案聯絡表，團隊快速拍板方向。
3. **繪製與精修（CSP）**：`merch_open_in_csp` 開啟檔案精修筆觸或自繪裝飾，以 300 DPI RGB 存出 `.psd`。
4. **套版與合成（Photoshop MCP）**：在 Photoshop 2025 載入 `07_Merch_Design_Prep\RoboMaster_GSR_Master.aco` 與對應模板（`07_Merch_Design_Prep\templates\Template_*.psd`），替換智慧型物件、置入 UTF-8 繁/簡/英/日賽道字體並對齊 `08_Tools_And_MCP\dielines\*.svg` 刀模。
5. **自動化印前檢查（Preflight）**：
   ```text
   呼叫 merch_preflight_check(
     file_path="E:\\RoboMaster-GoodSmilingRacing-image\\...\\Final_Badge_58mm.psd",
     preset="badge_58mm"
   )
   ```
   確認回傳狀態為 `PASS`（若出現 `WARN` 須人工逐項複核）。
6. **工廠分層打包交付**：依下表逐項勾選確認後交付印廠打樣。

### 8.2 印刷廠交付檢核表（Print Factory Handoff Checklist）

#### 共通必檢項目（所有 SKU）
- [ ] **尺寸與出血**：畫布總像素與目標 `trim_mm + 2 * bleed_mm` 在 300 DPI 下誤差 <= ±1%（滑鼠墊 900×400 mm 至少 >= 150 DPI，建議 300 DPI）。
- [ ] **安全邊距**：所有關鍵文字、戰隊隊徽、角色臉部均位於 `SAFE_AREA` 綠線之內（徽章 58mm 須在 Ø52mm 內；滑鼠墊須離邊 >= 15mm 避開鎖邊車縫）。
- [ ] **非印刷輔助層已關閉**：正式印刷圖層中已隱藏 `_GUIDES`、`BLEED_AREA`、`SAFE_AREA` 與 `DIMENSIONS_AND_SPECS`（除非印廠要求將刀模留於獨立向量層）。
- [ ] **文字轉外框 / 點陣化**：交付給沒有本機字體的印廠前，務必將 Photoshop 文字層「轉換為形狀（Convert to Shape）」或複製合併為 300 DPI 清晰點陣層，同時保留一份可編輯原始 `.psd` 歸檔。
- [ ] **色彩模式確認**：
  - 數碼印刷 / UV 壓克力 / 熱昇華桌墊 / DTF 服飾印花：交付 **RGB (sRGB IEC61966-2.1)** 通常色域最鮮豔（尤以 `#FC036E` 桃紅與 `#26A197` 初音青最明顯）。
  - 傳統四色膠印（徽章大量印刷 / 海報 / 證件卡）：依印廠指定轉換為 **CMYK（Japan Color 2001 Coated）** 並人工檢視螢光桃紅/青綠是否灰暗，必要時改指定 Pantone 專色。

#### 特殊工藝加檢項目
- [ ] **壓克力立牌（150mm）& 鑰匙圈（60mm）**：
  - [ ] 背景完全透明（`merch_preflight_check` 之 `transparency` 為 `PASS`）。
  - [ ] 獨立 `CUTLINE`（向量紅線，距圖案外緣預留 2–3 mm 透明壓克力邊）與 `WHITE_INK`（白墨專色層，較彩色圖案內縮 **0.2–0.3 mm / 約 2–3 px @ 300 DPI** 避免露白邊）。
  - [ ] 立牌底部插榫寬度與底座插槽厚度（標配 3mm 壓克力板，插槽實切約 2.9–3.0mm 緊配）已與印廠確認。
  - [ ] 鑰匙圈頂部吊耳中心留有 Ø3.5mm 打孔位且外圍透明邊厚 >= 2.5mm 防斷裂。
- [ ] **Pit Pass 賽道證件卡（90×130mm）**：
  - [ ] 頂部 15×4 mm 掛繩孔槽避讓區內無任何重要標題或 Logo。
  - [ ] 雙面印刷時正面（Front）與背面（Back）檔案尺寸完全一致並註明上下方向（頭對頭）。
- [ ] **戰隊服飾（AVIREX 外套 / 衛衣 / T-Shirt DTF & 刺繡）**：
  - [ ] DTF 燙畫稿件嚴禁半透明羽化毛邊（Alpha 邊緣須實心乾淨，避免白膠溢邊）。
  - [ ] 刺繡隊徽線條寬度 >= 1.5 mm、最小字高 >= 5 mm，並附上對應 Pantone / 繡線色號表。

#### 建議交付命名規範
```text
RMxGSR2025_<SKU>_<Variant>_<TrimSize>_300dpi_<ColorMode>_<YYYYMMDD>.<ext>
範例：
RMxGSR2025_Badge58mm_RedAlliance_58mm_300dpi_CMYK_20261210.psd
RMxGSR2025_Standee150mm_MikuMain_100x150mm_300dpi_RGB_WhiteInk_Cutline_20261210.psd
```

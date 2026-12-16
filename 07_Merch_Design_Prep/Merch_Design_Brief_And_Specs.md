# RoboMaster × GOODSMILE RACING（賽車初音）周邊設計簡報與生產規格書

> 本文件為 `RoboMaster × GOODSMILE RACING / Racing Miku` 聯名戰隊周邊之**視覺總綱與工廠打樣生產規範**。所有色彩標準對應同目錄之 [master_palettes.json](master_palettes.json)、[RoboMaster_GSR_Master.aco](RoboMaster_GSR_Master.aco)、[RoboMaster_GSR_Master.gpl](RoboMaster_GSR_Master.gpl)、[RoboMaster_GSR_Master.css](RoboMaster_GSR_Master.css) 與 [design_tokens_w3c.json](design_tokens_w3c.json)；各品項嚴選高清參考圖請對照 [Curated_Merch_References.md](Curated_Merch_References.md)。

---

## 一、設計目標與品牌融合策略（GSR × RoboMaster 視覺語言）

將 **GOODSMILE RACING（GSR）** 的「日系動漫競速 × Super GT 專業賽車服 × AVIREX 軍工維修站制服」與 **RoboMaster（機甲大師）** 的「紅藍陣營競技 × CNC 碳纖機甲 × 戰術工業 HUD」融合為具備高辨識度的跨界戰隊美學：

### 1.1 雙線色彩系統（推薦落地方案）
| 視覺支線 | 核心色票（取自 `RoboMaster_GSR_Master.aco`） | 適用場景與周邊品項 |
|---|---|---|
| **A. 主線潮流應援版（2025 望月けい × GSR）** | 初音青綠 `#26A197` + 街頭桃紅 `#FC036E` + 賽場碳黑 `#10141C` + 賽車純白 `#FCFCFC` + 裝甲石板灰 `#4A5C6D` | 吧唧徽章、壓克力立牌/掛件、桌墊、A3/A4 海報、應援 T-Shirt |
| **B. 賽場紅藍陣營雙版本（RoboMaster Arena）** | 紅方 `#FF2A3C`（印刷友善 `#E5243B`）或 藍方 `#00A8FF`（印刷友善 `#0078FF`）+ 賽場碳黑 `#10141C` + 戰術青 `#00E5FF` + 警示琥珀 `#FFB800` | 機器人裝甲貼紙、Pit Pass 工作證、AVIREX 風格戰隊隊服、隊旗 |
| **C. 經典機械師限定版（2020 / 2022 機能風）** | 2020 赤紅 `#EF102C` + 電光紫 `#6849C0`；或 2022 螢光萊姆綠 `#A1E007` + 青藍 `#1EC5D3` + 碳黑 | 機械組限定衛衣、工具箱貼紙、高對比夜間反光周邊 |

### 1.2 圖形母題與工業資訊排版（整合 HUD 語彙）
1. **賽道與維修站元素（GSR 基因）**：
   - 黑白/撞色方格旗（Checkered Flag）漸層過渡、斜向速度線、Super GT 車號框（如 `04` / `00` 雙位數方框）、胸口/肩臂贊助商矩陣排版（參考 `04_GSR_Official_Racing_Suits/` 之 FIA 賽車服與 AMG GT3 塗裝）。
   - 2025 特色輔助符號：X 眼小熊吉祥物（くまNOB / くまTK）、潑漆筆觸、擴音器聲波、安全帶卡扣與火花塞（參考 `03_PS_Layered_Costumes/` 拆解圖層）。
2. **機甲 HUD 與工業技術標籤（RoboMaster × Death Stranding UI 語彙）**：
   - 建議直接跨目錄參考本機歸檔之 **`E:\DeathStranding-ui-study-README\`**（`Amamiyaren-1/DeathStranding-ui-study` 視覺研究與 35 份動態/靜態 HUD 媒體檔案，包含 `README.md`、`docs/media/grayridge.jpg`、`docs/media/slope-section.jpg`、`docs/media/station-cutaway.jpg`、`docs/media/research/scan-layers.jpg` 等），萃取以下硬核視覺手法用於 **Pit Pass、機器人裝甲貼紙、工裝袖章與工業警告標籤**：
     - **超細引線（Hairline Callouts, 0.5–1.0 pt）與微縮座標刻度**：在角色立繪或機器人輪廓旁標註機體型號、頻率、編號、重心座標。
     - **傾斜/懸垂資料字列與留黑視窗**：利用等寬技術字體（Monospace / Condensed Sans，如 DIN Condensed、Eurostile、JetBrains Mono、思源黑體 Medium/Bold）搭配條碼、QR Code、警告斜紋（`#FFB800` + `#10141C`）。
     - **點陣/剖面線稿疊加**：將戰車或機器人零件剖面線稿以 15%–25% 透明度壓印在碳黑背景上，營造深邃工業層次感。

---

## 二、全品項周邊生產規格總表（300 DPI 精準換算）

> **像素換算公式**：`px = round(mm / 25.4 × 300)`。除寬幅隊旗（1500×900mm 實務可採 150 DPI 輸出以控制檔案體積）外，所有品項皆以 **300 DPI** 為製作基準。

| 品項 SKU | 成品尺寸 (mm) | 單邊出血 (mm) | 含出血完稿尺寸 (mm) | 含出血像素 @300 DPI | 安全邊距 (mm，內縮) | 色彩模式 | 交付格式與關鍵規範 |
|---|---|---|---|---|---|---|---|
| **圓形徽章 / 吧唧 58mm** | Ø 58 × 58 | 6.0（捲邊包覆） | 70 × 70 | **827 × 827 px** | 5.0（核心圖文在 Ø48mm 內） | CMYK（打樣校色） | PSD/PNG；背景必須滿版延伸至 Ø70mm 捲邊區，避免白邊 |
| **圓形徽章 / 吧唧 75mm** | Ø 75 × 75 | 6.0（捲邊包覆） | 87 × 87 | **1028 × 1028 px** | 6.0（核心圖文在 Ø63mm 內） | CMYK | PSD/PNG；適合作為半身大頭精細閃底/拉絲銀蔥吧唧 |
| **壓克力立牌 150mm（本體）** | 100 × 150（最大框） | 3.0（輪廓外擴） | 106 × 156 | **1252 × 1843 px** | 4.0 | CMYK（或 sRGB UV 直噴依廠） | 分層 PSD/AI：**必含 `ART`、`WHITE_INK`、`CUTLINE` 三層** |
| **壓克力立牌底座（通用）** | 80 × 50 | 3.0 | 86 × 56 | **1016 × 661 px** | 4.0（避開插槽區） | CMYK / UV 專白 | 3.0mm 板厚標準插槽：**槽寬 2.85–2.95mm**，底座另加插槽刀模 |
| **壓克力鑰匙圈 / 掛件 60mm** | 60 × 60（最大框） | 3.0 | 66 × 66 | **780 × 780 px** | 3.0（避開吊孔區） | CMYK / UV 專白 | 吊孔直徑 **Ø3.0mm**，孔緣距外切線 ≥ 2.5mm；推薦 Q 版 `Rmiku2025_c01` |
| **超大電競桌墊 900×400** | 900 × 400 | 10.0（鎖邊裁切） | 920 × 420 | **10866 × 4961 px** | 20.0（鎖邊縫線內縮） | sRGB（熱昇華優先） | 300 DPI TIF/PNG/PSD；細緻邊框線勿貼近外緣 20mm 以防鎖邊歪斜 |
| **標準桌墊 800×300** | 800 × 300 | 10.0（鎖邊裁切） | 820 × 320 | **9685 × 3780 px** | 15.0 | sRGB（熱昇華優先） | 300 DPI TIF/PNG/PSD；佳績布/粗面布需提高對比度 +5–8% |
| **服飾後背大圖（Tee / Hoodie / 夾克）** | 297 × 420（A3） | 0（透明底獨立圖案） | 297 × 420 | **3508 × 4961 px** | 10.0（領口下移 80mm） | sRGB（DTF） / 專色（絲印） | 透明底 PNG（禁止半透明羽化邊緣！DTF 白墨底層須實色 ≥ 95% 不透明） |
| **服飾前胸徽章（DTF / 刺繡）** | 90 × 90 | 0 | 90 × 90 | **1063 × 1063 px** | 5.0 | 專色 Pantone / 繡線號 | 刺繡最小線寬 **≥ 1.2mm**、英文字高 **≥ 5.0mm**、中文字高 **≥ 8.0mm** |
| **AVIREX 風格袖章 / 魔術貼章** | 80 × 80（圓/盾） | 0（包邊鎖縫） | 80 × 80 | **945 × 945 px** | 4.0（鎖邊寬 3mm） | 繡線色卡（≤ 7 色） | 向量 AI/PDF + 300 DPI 預覽；魔術貼勾面背底，適合 MA-1/教練夾克 |
| **A5 異形模切貼紙組（Kiss-cut）** | 148 × 210 | 3.0（底紙滿版） | 154 × 216 | **1819 × 2551 px** | 5.0（單貼間距 ≥ 4mm） | CMYK | 單張貼紙外擴白邊 1.5–2.0mm；獨立 `KISS_CUT` 向量專色刀線層 |
| **機器人裝甲貼紙 / 車身拉花條** | 240 × 120（模組化） | 3.0 | 246 × 126 | **2906 × 1488 px** | 6.0 | CMYK + 專色螢光可選 | 3M / 車貼級防水 PVC + 霧面冷裱防刮膜；**嚴格避開裁判系統禁區** |
| **戰隊大隊旗 1500×900** | 1500 × 900 | 15.0（車縫折邊） | 1530 × 930 | **18071 × 10984 px** *(150 DPI: 9035×5492)* | 40.0（左側旗桿套筒 60mm） | CMYK / sRGB 熱昇華 | 春亞紡/經編布雙透熱昇華；左側預留 60mm 穿桿套筒區不可放主標 |
| **掛布 / 掛軸 B2** | 515 × 728 | 10.0（上下掛桿） | 535 × 748 | **6319 × 8835 px** | 25.0（上下包桿避讓） | sRGB（桃皮絨/雙面絨） | 桃皮絨色彩偏暖、需略微降黃；上下各 25mm 為穿桿折縫區 |
| **宣傳海報 A3** | 297 × 420 | 3.0 | 303 × 426 | **3579 × 5031 px** | 10.0 | CMYK（ISO Coated v2） | 200–250g 銅版紙/啞粉紙覆霧膜；文字轉外框（Create Outlines） |
| **宣傳海報 / 場刊單頁 A4** | 210 × 297 | 3.0 | 216 × 303 | **2551 × 3579 px** | 8.0 | CMYK | 文字最小字號 ≥ 7pt；黑色小字一律使用單色黑 `C0 M0 Y0 K100` |
| **賽事工作證 Pit Pass 90×130** | 90 × 130 | 3.0 | 96 × 136 | **1134 × 1606 px** | 6.0（頂部打孔避讓 **15mm**） | CMYK（PVC 卡直印） | 0.76mm PVC 磨砂卡；頂部中心預留 14×3.5mm 橢圓掛繩孔（距上緣 6mm） |
| **戰隊掛繩 Lanyard 20×900** | 900 × 20（展開） | 2.0（上下溢色） | 904 × 24 | **10677 × 283 px** | 3.0（上下各內縮 3mm） | sRGB（雙面熱昇華） | 滌綸斜紋/絲光織帶 20mm 寬；金屬龍蝦扣 + 安全插扣；採 180mm 循環拼貼 |

---

## 三、關鍵工藝與防呆檢核清單（Print-Factory Rules）

### 3.1 壓克力立牌 & 鑰匙圈（Cutline + White Ink 專色規則）
1. **圖層結構順序（由上至下）**：
   - `CUTLINE`（向量路徑，純色洋紅 `C0 M100 Y0 K0` 或專色 `CutContour`，0.25pt 描邊無填色；所有轉角圓角 ≥ R1.5mm 防刮手/防崩裂）。
   - `WHITE_INK`（白墨專色層，100% 實黑或專色 `SpotWhite` 標記需墊白區域；**邊緣必須向內縮 0.15–0.20mm（約 2 px @300 DPI）**，避免白墨外露形成毛邊）。
   - `ART_FRONT` / `ART_BACK`（雙面不同圖時需提供兩層，背面圖須水平鏡像並由廠家以「彩-白-黑-白-彩」夾層直噴）。
   - `_GUIDES`（出廠前必須隱藏之輔助線與插槽標尺組）。
2. **插槽與底座力學**：
   - 3.0mm 壓克力板實測厚度通常介於 2.85–3.05mm，立牌底部插榫建議寬 22–30mm、深 4.5mm；底座插槽刀線開 **2.90mm 寬**（若緊配要求高可先打樣 2.85 / 2.90 / 2.95mm 三組測試）。
   - 150mm 高度人物若姿勢偏重心（如 `Rmiku2025_02` 動態踢腿），插榫須位於人物重心正下方，或改採雙插榫設計防止傾倒。

### 3.2 團隊服飾（AVIREX 夾克 / Hoodie / T-Shirt：DTF vs 刺繡）
| 工藝類型 | 最佳應用位置 | 核心製檔規範 | 避坑提醒 |
|---|---|---|---|
| **DTF 柯式白墨燙畫** | 後背滿幅 A3 角色主圖、袖側多色漸層、前胸小圖 | 300 DPI 透明底 PNG、sRGB；禁止低於 10% 透明度之軟羽化外發光（會導致白墨顆粒灰邊），請改用半色調網點（Halftone）表現漸層 | 深色衣物（碳黑 `#10141C` / 炭灰 `#2B2F36`）面積過大的實心色塊會顯悶熱，建議鏤空底色「借布底色」透氣 |
| **高密度電腦刺繡 / 貼布繡** | 左胸隊徽（90×90mm）、AVIREX 風格臂章（80×80mm）、領後車號 | 向量 AI/EPS，色數建議 ≤ 7 色；字體筆畫寬度 ≥ 1.2mm、細節間距 ≥ 1.0mm | 細緻動漫角色臉部不宜直接小尺寸平繡，應改用「簡化幾何隊徽 / X 眼小熊線稿 / GOODSMILE × RM 編號章」 |
| **絲網印（厚板/反光漿）** | 大批量應援 T-Shirt、機械組工裝警示條 | 分色專色稿（Pantone Solid Coated）；反光銀漿/夜光青漿單獨出網版 | 單色或 2–3 色幾何撞色（如 `#26A197` + `#FC036E` + `#FCFCFC`）性價比最高且耐水洗 |

### 3.3 RoboMaster 機器人裝甲貼紙 & 痛機拉花安全規則
1. **裁判系統合規避讓（關鍵！）**：
   - **裝甲板正面的發光燈條、壓力感測打擊面中心區域、數字貼紙官方位置、以及紅/藍陣營識別燈柱嚴禁貼覆不透光貼紙**。
   - 聯名痛機拉花應設計於：**非打擊區護甲板、雲台外罩側面、底盤裙甲、彈艙蓋、電池艙蓋及車體結構鋁型材側面**。
2. **材質與耐候**：
   - 推薦 3M 鑄造級或高延展導氣槽 PVC 車貼 + **霧面保護膜**（賽場強光攝影機下霧面不反光，且可抵抗 17mm/42mm 彈丸擦傷）。
   - 工業警語標籤設計建議參考 `E:\DeathStranding-ui-study-README\` 的細線模組標籤風格（如 `CAUTION // 24V CAPACITOR`、`UNIT-04 // GSR×RM SPEC`、`ARMOR PLATE DO NOT OBSTRUCT`）。

### 3.4 色彩與解析度統一檢核（交付前必查）
- **高清分層 PSD 優先使用**：`00_Raw_Source_Rmiku2025/` 僅保留早期 `464–800 px` 原始圖庫備份；**實際印前合版請優先取用 `03_PS_Layered_Costumes/` 中已完成高清重建之 21 份分層 PSD**（`1131×1600` 至 `2580×2976` / `2296×3284` px，具備非破壞性圖層遮罩與零白邊色彩去污，詳見 [Cutout_Rebuild_Report.md](../03_PS_Layered_Costumes/Cutout_Rebuild_Report.md) 與 [asset_inventory.json](asset_inventory.json)）。製作 **900×400mm 桌墊或 A3 海報** 時，請搭配向量賽車拉花與 HUD 元素，並以 `merch_preflight_check` 檢核輸出之 300 DPI 解析度與出血尺寸。
- **黑版與印刷濃黑**：大面積碳黑背景（如桌墊、海報）CMYK 建議設為四色濃黑 `C40 M30 Y30 K100`（總墨量 ≤ 280%），避免純 `K100` 印出偏灰；但 10pt 以下細小黑字務必保持單色黑 `C0 M0 Y0 K100` 防止套印重影。

---

## 四、現成 300 DPI PSD 範本與精準 SVG 刀模索引

以下範本與刀模皆已透過本機 `photoshop` 與 `merch-tools` MCP 自動產製並通過 300 DPI 印前檢核（Preflight PASS），設計師可直接開啟套版（完整操作與工具串接請參閱 [Toolchain_Integration_Guide.md](../08_Tools_And_MCP/Toolchain_Integration_Guide.md)）：

| 品項 | 300 DPI Starter PSD 範本（`templates/`） | 預覽圖 | 精準 mm 向量 SVG 刀模（`08_Tools_And_MCP/dielines/`） |
|---|---|---|---|
| **徽章 58mm** | [Template_Badge_58mm_300dpi.psd](templates/Template_Badge_58mm_300dpi.psd)（827×827 px，含 6mm 出血） | [PNG](templates/Template_Badge_58mm_300dpi.png) | [dieline_badge_58mm.svg](../08_Tools_And_MCP/dielines/dieline_badge_58mm.svg) |
| **徽章 75mm** | *可透過 `ps_create_merch_template(preset="badge_75mm")` 即時生成* | — | [dieline_badge_75mm.svg](../08_Tools_And_MCP/dielines/dieline_badge_75mm.svg) |
| **壓克力立牌 150mm** | [Template_AcrylicStandee_150mm_300dpi.psd](templates/Template_AcrylicStandee_150mm_300dpi.psd)（1299×1890 px，含 `CUTLINE` 與 `WHITE_INK` 層） | [PNG](templates/Template_AcrylicStandee_150mm_300dpi.png) | [dieline_standee_150mm.svg](../08_Tools_And_MCP/dielines/dieline_standee_150mm.svg) |
| **壓克力鑰匙圈 60mm** | *可透過 `ps_create_merch_template(preset="keychain_60mm")` 即時生成* | — | [dieline_keychain_60mm.svg](../08_Tools_And_MCP/dielines/dieline_keychain_60mm.svg) |
| **電競桌墊 900×400** | [Template_Mousepad_900x400_300dpi.psd](templates/Template_Mousepad_900x400_300dpi.psd)（10748×4843 px，含 5mm 預設出血） | [PNG](templates/Template_Mousepad_900x400_300dpi.png) | [dieline_mousepad_900x400.svg](../08_Tools_And_MCP/dielines/dieline_mousepad_900x400.svg) |
| **賽事工作證 Pit Pass 90×130** | [Template_PitPass_90x130_300dpi.psd](templates/Template_PitPass_90x130_300dpi.psd)（1134×1606 px，含 3mm 出血與打孔標記） | [PNG](templates/Template_PitPass_90x130_300dpi.png) | [dieline_pit_pass_90x130.svg](../08_Tools_And_MCP/dielines/dieline_pit_pass_90x130.svg) |
| **A5 異形貼紙組** | *可透過 `ps_create_merch_template(preset="sticker_sheet_a5")` 即時生成* | — | [dieline_sticker_sheet_a5.svg](../08_Tools_And_MCP/dielines/dieline_sticker_sheet_a5.svg) |

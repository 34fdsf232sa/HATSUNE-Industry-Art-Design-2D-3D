# RoboMaster × GOODSMILE RACING 2020 機甲機械師風格 A5 異形模切貼紙組 — 印前與改字交接說明

> 本套貼紙以 **2020 Racing Miku 機甲長靴機械師（LEN[A-7]）** 高清原圖拆解圖層為核心，結合 **GSR 賽車編號／方格旗語彙** 與 **RoboMaster × Death Stranding 工業 HUD 戰術介面元素**，已依 **A5 異形半斷模切（Kiss-Cut）300 DPI** 印前規範於 Adobe Photoshop 2025 組裝完成並通過預檢（Preflight PASS）。

---

## 一、交付檔案清單

| 檔案 | 用途說明 | 規格 / 狀態 |
|---|---|---|
| [`RM_GSR_2020Mecha_StickerSheet_A5_300dpi.psd`](RM_GSR_2020Mecha_StickerSheet_A5_300dpi.psd) | **主設計可編輯 PSD**（含 9 枚獨立貼紙智慧型物件、25 層活字佔位文字、`WHITE_INK`、`CUTLINE`、`_GUIDES`） | `1819 × 2551 px`（`154 × 216 mm` @ `300 DPI` / RGB） |
| [`RM_GSR_2020Mecha_StickerSheet_A5_Preview.png`](RM_GSR_2020Mecha_StickerSheet_A5_Preview.png) | 成品視覺預覽圖（已隱藏 `_GUIDES`、 `CUTLINE`、`WHITE_INK`） | `1819 × 2551 px` @ `300 DPI` |
| [`RM_GSR_2020Mecha_StickerSheet_A5_CutlineProof.png`](RM_GSR_2020Mecha_StickerSheet_A5_CutlineProof.png) | 含 100% 洋紅 `#FF00FF` 模切刀線疊加校對圖 | `1819 × 2551 px` @ `300 DPI` |
| [`RM_GSR_2020Mecha_StickerSheet_A5_WhiteInk.png`](RM_GSR_2020Mecha_StickerSheet_A5_WhiteInk.png) | 獨立白墨專色遮罩預覽（已內縮 `2 px` / `~0.17 mm` 避白邊） | `1819 × 2551 px`（黑底白墨示意） |
| [`RM_GSR_2020Mecha_StickerSheet_A5_Cutline.svg`](RM_GSR_2020Mecha_StickerSheet_A5_Cutline.svg) | 向量 mm 級精密模切刀版檔（含 `Bleed`、`Trim`、`Safe`、`CutContour` 9 條封閉路徑） | `154.009 × 215.985 mm` SVG XML |

---

## 二、9 枚貼紙 SKU 配置與建議貼附位置

| 編號 | 圖層名稱 | 造型與視覺內容 | 建議用途與貼附位置 |
|---|---|---|---|
| **S01** | `S01_Hero_2020_FullDieCut` | 2020 機甲初音全身高清異形貼（配雙色戰盾背板與 `UNIT 01 // MECHA` 標籤） | 筆電 A 面主視覺、零件收納箱正蓋 |
| **S02** | `S02_Bust_MechanicEmblem` | 八角形戰術機械師胸章貼（`TEAM NAME` / `RM×GSR 2026` HUD 準星環） | 工具箱上蓋、電競主機側板、頭盔側貼 |
| **S03** | `S03_Prop_ImpactWrench` | 氣動衝擊扳手特寫 + HUD 標註牌（`IMPACT WRENCH` / `PIT CREW // SPEC-2020`） | 維修站氣動工具箱、充電器 / 電池箱 |
| **S04** | `S04_Armor_CautionBar_Hazard` | 黃黑斜紋高對比警示條（`CAUTION // 24V SYSTEM` / `UNIT 01 · DO NOT OBSTRUCT ARMOR`） | 機器人電池艙蓋、主控蓋板、底盤裙甲側面 |
| **S05** | `S05_Armor_TeamPlate` | Super GT × RoboMaster 賽車車號牌（`01` / `TEAM NAME` / 條碼） | 機器人非打擊區護甲、雲台外罩側面、輸送箱 |
| **S06** | `S06_HUD_TelemetryTag` | 死亡擱淺風格遙測 HUD 卡（`UNIT 01 // TELEMETRY`、`PWR: 24.0V`、`GIMBAL: OK`） | 筆電掌托／外殼、遙控器、工程師水杯／平板殼 |
| **S07** | `S07_MechaBoot_MiniDieCut` | 2020 輪胎跟機甲長靴特寫貼（`MECHA-2020`） | 手機殼、筆記本封面、小型零件盒 |
| **S08** | `S08_Mini_WarningSquare` | 賽車方格旗紅標（`PIT PASS // OK` / `UNIT 01`） | 出賽檢查合格封條感裝飾、電池標記 |
| **S09** | `S09_Mini_CheckeredStrip` | GSR 黑白方格 × 戰術青紅斜條貼（`TEAM NAME` / `FIGHT RM!!`） | 滑鼠／手把邊框、車架鋁型材側面拉花 |

> **RoboMaster 賽場張貼安全提醒**：貼於參賽機器人時，請務必**避開裁判系統裝甲板正面發光燈條、壓力感測打擊面中心區、官方數字貼紙區與紅藍陣營識別燈柱**，僅可貼覆於非打擊區護甲、底盤裙甲、彈艙／電池艙外蓋或結構件側面。

---

## 三、PSD 圖層結構與改字方式（保留活字）

PSD 由上至下依序為：
1. `_GUIDES`（預設隱藏）：3mm 出血框（洋紅）、148×210mm 成品裁切框（青）、5mm 安全邊距框（綠）。**送印前請保持隱藏或刪除**。
2. `CUTLINE`（預設開啟）：9 枚貼紙對應之 `CUTLINE_KISS_CUT` 3px 洋紅刀線校對層。**輸出純彩印圖層時請隱藏，並改以 SVG `CutContour` 交給印刷廠**。
3. `TEXT_EDITABLE`（預設開啟）：全部 **25 個原生 Photoshop 可編輯文字圖層**（使用本機已驗證字型 `Bahnschrift-Bold`、`Bahnschrift-BoldCondensed`、`Consolas-Bold`、`NotoSansSC-Black`、`NotoSansSC-Medium`）：
   - 替換戰隊名稱：編輯 `TXT_Header_TeamName`、`TXT_S02_Top`、`TXT_S05_TeamName`、`TXT_S09_Team` 中的 `TEAM NAME`。
   - 替換車輛編號：編輯 `TXT_Header_Unit`、`TXT_S01_Tag`、`TXT_S04_Sub`、`TXT_S05_Number`（`01`）、`TXT_S06_Hdr`、`TXT_S08_Sub` 中的 `UNIT 01` / `01`。
   - 替換年度或聯盟文字：編輯 `TXT_Header_Spec`、`TXT_S02_Bottom`、`TXT_S05_Sub`、`TXT_S06_Row2` 中的 `RM×GSR 2026`。
4. `STICKERS_ART`（預設開啟）：`S01`～`S09` 獨立智慧型物件圖層，可單獨移動或隱藏。
5. `WHITE_INK`（預設隱藏）：9 枚貼紙合併並向內縮 `2 px`（約 `0.17 mm`）之純白墊底白墨層，確保切邊不露白底溢邊。
6. `BG`（預設開啟）：`1819 × 2551 px` 滿版碳黑工程網格底紙（100% 不透明，無漏白邊）。

---

## 四、印刷廠送印規格與發包檢核清單

- **尺寸與出血**：成品 A5 `148 × 210 mm`；四邊含 `3 mm` 滿版出血總尺寸 `154 × 216 mm`（`1819 × 2551 px @ 300 DPI`）。貼紙間距最小實測 `51.0 px`（`4.32 mm` ≥ 4.0 mm 安全間距）。
- **推薦材質工藝**：防水鑄造級 PVC 車貼級不乾膠 + **霧面（啞光）冷裱保護膜**（耐手汗刮磨且賽場攝影不反光）；若採透明底或金屬銀底貼紙，務必一併交付 `WHITE_INK` 專色層。
- **色彩與文字交付**：
  1. 若印刷廠採 UV / 數位不乾膠直噴機，維持現有 **sRGB** 即可呈現高飽和赤紅 `#EF102C` 與電光青 `#00E5FF`；若走傳統柯式四色印刷，請先另存副本並轉為 `CMYK（Japan Color 2001 Coated）` 校色。
  2. 完成改字後，請將 `TEXT_EDITABLE` 群組轉為形狀或發送轉曲 PDF，並將 [`RM_GSR_2020Mecha_StickerSheet_A5_Cutline.svg`](RM_GSR_2020Mecha_StickerSheet_A5_Cutline.svg) 內的 `CutContour` 設為專色不列印刀線層一併發包。

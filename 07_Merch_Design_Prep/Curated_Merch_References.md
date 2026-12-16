# RoboMaster × GOODSMILE RACING 精選周邊設計參考索引（Curated Merch References）

> 本文件依據 [asset_inventory.json](asset_inventory.json) 之全量尺寸與雜湊審核結果編製，為每項 RoboMaster × GSR 周邊 SKU 精選**已驗證高解析度（排除全部 13 張低於 400px 之 Pinterest 縮圖，且確認 0 重複雜湊）**之參考素材，橫跨：
> - `00_Raw_Source_Rmiku2025/` & `03_PS_Layered_Costumes/`（21 份**高清重建非破壞性圖層遮罩 PSD**（`1131×1600` 至 `2580×2976` / `2296×3284` px）、`HD_Originals/` 原畫、`qa_proofs/` 驗收圖與 14 張 2025 原始立繪，詳見 [Cutout_Rebuild_Report.md](../03_PS_Layered_Costumes/Cutout_Rebuild_Report.md) 與 [ALL_21_Cutouts_QA_Overview.png](../03_PS_Layered_Costumes/qa_proofs/ALL_21_Cutouts_QA_Overview.png)）
> - `04_GSR_Official_Racing_Suits/`（35 張 GSR 官方車手服、AVIREX 聯名隊服、AMG GT3 塗裝與 Supporters 實拍）
> - `06_Pinterest_Element_References/`（187 張通過品質審核之 10 大類結構/服飾/道具設計參考）
> - 跨目錄 HUD / 技術字體參考：`E:\DeathStranding-ui-study-README\`（保留於原路徑，作為 Pit Pass、機器人裝甲貼紙與工業標籤排版參考）

---

## 一、圖庫品質審核摘要（來自 `asset_inventory.json`）

| 審核項目 | 數據 | 處理原則 |
|---|---|---|
| 總索引檔案數（目錄 `00`–`06`） | **533 檔**（含 465 張圖檔、21 份高清分層 PSD、21 份色板檔、26 份文件/資料） | 全量登錄 SHA-256、寬高 W×H 與年份標籤 |
| Pinterest 參考圖審核（目錄 `06`） | **200 張**（10 類 × 20 張） | 全數檢核 `min(width, height) < 400` 與 SHA-256 重複性 |
| 低解析度標記（`< 400px`） | **13 張**（標記為 `low_res_lt_400px`） | **本精選清單已全面排除**，僅供概念輪廓掃覽，勿作細節描繪 |
| Pinterest 重複檔案雜湊（Duplicate SHA-256） | **0 組**（200 張 Pin 內無重複檔；全庫 9 組跨目錄重複均為 `00`/`HD_Originals` 原畫備份或 `2025_KV` 共用遮罩） | Pinterest 參考圖庫純淨度 100% |
| 可直接引用之高解析 Pinterest 參考 | **187 張**（多數為 `736px` 寬度以上高清原圖） | 下列各 SKU 皆由這 187 張與 `03`/`04` 高清檔精選 |

---

## 二、各周邊 SKU 精選高解析參考對照表

### 1. 圓形徽章 / 吧唧（Badge 58mm / 75mm）
- **設計重點**：圓形構圖聚焦人物臉部/肩頸＋高識別頭飾與小道具，外環加入車號或賽道方格裝飾圈；75mm 適合華麗半身＋金屬拉絲/閃底工藝。
- **推薦主體素材（`03_PS_Layered_Costumes` 分層 PSD，可直接開關頭飾/人物摳像圖層）**：
  - [Rmiku2025_c01.psd](../03_PS_Layered_Costumes/Rmiku2025_c01.psd)（2000×1640 px，高清重建 Q 版雙熊＋GSR 擴音器，58mm 圓徽構圖最穩）
  - [Rmiku2025_01.psd](../03_PS_Layered_Costumes/Rmiku2025_01.psd)（2400×2400 px，2025 主視覺方正構圖，頭飾方格發夾＋雙熊辨識度極高）
  - [RacingMiku_2025_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2025_KV.psd)（2400×2400 px，高清無雜邊主視覺摳像與 `01_Head_Twintails_BearHairclip` 非破壞性遮罩圖層）
  - [RacingMiku_2020_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2020_KV.psd)（1769×2048 px，原生高清機械師耳麥造型，極契合 RoboMaster 工程師主題）
- **頭飾 / 配件細節參考（`06_Pinterest_Element_References`）**：
  - [07_Headwear / 11_948500371503935334.jpg](../06_Pinterest_Element_References/07_Headwear_Crown_WitchHat_Headset/11_948500371503935334.jpg)（736×1214 px — 賽博未來感耳麥結構）
  - [07_Headwear / 13_387520742943725959.jpg](../06_Pinterest_Element_References/07_Headwear_Crown_WitchHat_Headset/13_387520742943725959.jpg)（736×1042 px — 硬挺帽飾與星徽焦點）
  - [07_Headwear / 20_4609152822061288832.jpg](../06_Pinterest_Element_References/07_Headwear_Crown_WitchHat_Headset/20_4609152822061288832.jpg)（735×1051 px — 刺繡貝雷帽細節）

---

### 2. 壓克力立牌（150mm）& 壓克力鑰匙圈（60mm）
- **設計重點**：全身剪影輪廓必須清晰且具動態張力；底座融入賽道起跑格 / 紅藍裝甲編號；鑰匙圈推薦單角色＋單一核心道具（扳手/擴音器）避免細碎突刺斷裂。
- **推薦分層立繪素材（`03_PS_Layered_Costumes`）**：
  - [RacingMiku_2025_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2025_KV.psd)（2400×2400 px — 2025 應援主視覺高清全身）
  - [RacingMiku_2022_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2022_KV.psd)（2580×2976 px — neco 機能緊身衣＋揮旗高清輪廓，非常適合異形刀模）
  - [RacingMiku_2024_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2024_KV.psd)（2398×1348 px — 未來競速魔女＋機械掃帚高清去背）
  - [Rmiku2025_rd1.psd](../03_PS_Layered_Costumes/Rmiku2025_rd1.psd)（1771×2712 px — 岡山站原生高清機械劍士＋火花塞，直立比例天生適配 150mm 立牌）
  - [Rmiku2025_rd5.psd](../03_PS_Layered_Costumes/Rmiku2025_rd5.psd)（1645×2000 px — 鈴鹿站氣動衝擊扳手＋輪胎堆，與機器人維修站絕配）
  - [Rmiku2025_c01.psd](../03_PS_Layered_Costumes/Rmiku2025_c01.psd)（2000×1640 px — 60mm 壓克力鑰匙圈首選 Q 版）
- **服裝廓形與道具結構參考（`04` & `06`）**：
  - [GSR_2025_Supporters_WF_Group.jpg](../04_GSR_Official_Racing_Suits/GSR_2025_Supporters_WF_Group.jpg)（1280×853 px — 2025 實體服裝比例與粉白條紋襪層次）
  - [GSR_2022_Supporters_3.jpg](../04_GSR_Official_Racing_Suits/GSR_2022_Supporters_3.jpg)（1280×854 px — 機能風服飾反光條與厚底靴實物）
  - [06_Boots / 14_1011550766334737974.jpg](../06_Pinterest_Element_References/06_Stockings_Platform_Mecha_Boots/14_1011550766334737974.jpg)（736×980 px — 機甲厚底長靴線條）
  - [08_Props / 13_790170697127395865.jpg](../06_Pinterest_Element_References/08_Props_Wrench_Flag_Megaphone_Staff/13_790170697127395865.jpg)（736×1374 px — 科幻衝擊扳手硬表面拆件，適合聯名底座或武器道具加筆）
  - [08_Props / 01_315603886404219965.jpg](../06_Pinterest_Element_References/08_Props_Wrench_Flag_Megaphone_Staff/01_315603886404219965.jpg)（736×1094 px — 工業管鉗/維修工具機械質感）

---

### 3. 電競桌墊 / 滑鼠墊（Mousepad 900×400mm & 800×300mm）
- **設計重點**：超寬 2.25:1 至 2.67:1 橫幅構圖；左區留白給鍵盤（擺放幾何賽道網格、車號與 HUD 剖面線），右區放置人物視覺主體或車手/應援團全景，邊緣預留 20mm 鎖邊安全區。
- **推薦橫幅視覺與構圖參考（`03` & `04`）**：
  - [RacingMiku_2025_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2025_KV.psd)（2400×2400 px — 高清主視覺獨立人物遮罩，背景可自由延展至 900×400）
  - [RacingMiku_2023_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2023_KV.psd)（2160×2160 px — 緋紅＋明黃高張力主視覺與雙青鴨吉祥物獨立分層）
  - [RacingMiku_2016_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2016_KV.psd)（1630×850 px — 烈焰速度感寬幅橫向延伸參考）
  - [GSR_2025_WF_Car_Supporters_1.jpg](../04_GSR_Official_Racing_Suits/GSR_2025_WF_Car_Supporters_1.jpg)（1280×853 px — 戰車＋人物橫向構圖平衡）
  - [GSR_2025_Spa24h_PitCrew_Car00.jpg](../04_GSR_Official_Racing_Suits/GSR_2025_Spa24h_PitCrew_Car00.jpg)（1280×853 px — 維修站實戰氛圍與深色空間層次）
- **服飾/拉花與 HUD 底紋參考（`06` & DeathStranding UI）**：
  - [09_FIA_Livery / 17_858358010231700902.jpg](../06_Pinterest_Element_References/09_FIA_Racing_Suit_Livery/17_858358010231700902.jpg)（736×1308 px — 賽道斜切流線分區比例）
  - 跨目錄 HUD 參考：`E:\DeathStranding-ui-study-README\docs\media\grayridge.jpg` 與 `slope-section.jpg`（用於鍵盤區左側的等高線/地形剖面與微縮座標刻度底紋）

---

### 4. 團隊服飾（AVIREX 風格夾克 / 連帽衛衣 Hoodie / 應援 T-Shirt）
- **設計重點**：借鏡 **GSR × AVIREX** 美式空軍機能剪裁，結合胸前隊徽、左右袖魔術貼/刺繡臂章、後背大面積 A3 賽道編號與角色剪影/潑漆主視覺，兼具「比賽現場隊服專業度」與「日常潮牌穿搭性」。
- **官方實物核心參考（`04_GSR_Official_Racing_Suits`）**：
  - [GSR_2023_AVIREX_TeamWear_Main.jpg](../04_GSR_Official_Racing_Suits/GSR_2023_AVIREX_TeamWear_Main.jpg)（1000×667 px — AVIREX 聯名教練夾克、工作服整體視覺）
  - [GSR_2023_AVIREX_TeamWear_Sub1.jpg](../04_GSR_Official_Racing_Suits/GSR_2023_AVIREX_TeamWear_Sub1.jpg)（1000×667 px — 胸章與前襟拉鍊機能細節）
  - [GSR_2023_AVIREX_TeamWear_Sub2.jpg](../04_GSR_Official_Racing_Suits/GSR_2023_AVIREX_TeamWear_Sub2.jpg)（1000×667 px — 後背大型字體與贊助商矩陣排版）
  - [GSR_2023_AVIREX_TeamWear_Sub3.jpg](../04_GSR_Official_Racing_Suits/GSR_2023_AVIREX_TeamWear_Sub3.jpg)（1000×667 px — 維修站馬甲/短袖制服配置）
  - [GSR_2026_AVIREX_SweatHoodie_White.jpg](../04_GSR_Official_Racing_Suits/GSR_2026_AVIREX_SweatHoodie_White.jpg)（970×750 px — 2026 最新白色刺繡連帽衛衣直接參考）
  - [GSR_2025_Drivers_Taniguchi_Kataoka_RacingSuit_Supporters.jpg](../04_GSR_Official_Racing_Suits/GSR_2025_Drivers_Taniguchi_Kataoka_RacingSuit_Supporters.jpg)（1280×853 px — 2025 賽車服最新胸/肩/袖標位置比例）
- **角色穿搭與分層參考（`03`）**：
  - [Rmiku2025_rd2.psd](../03_PS_Layered_Costumes/Rmiku2025_rd2.psd)（1400×2000 px — 富士站鏡音雙子白藍紅拼色賽車夾克＋工裝褲）
  - [Rmiku2025_rd7.psd](../03_PS_Layered_Costumes/Rmiku2025_rd7.psd)（2296×3284 px — 澳普利斯站原生超高解析敞開連帽機能夾克＋扣具腰帶）
- **高解析版型與細節參考（`06_Pinterest_Element_References`）**：
  - [10_AVIREX_Teamwear / 04_470978073558235388.jpg](../06_Pinterest_Element_References/10_PitCrew_AVIREX_Teamwear/04_470978073558235388.jpg)（736×1104 px — AVIREX 旗艦飛行夾克臂章與剪裁）
  - [10_AVIREX_Teamwear / 19_4599512337846398848.jpg](../06_Pinterest_Element_References/10_PitCrew_AVIREX_Teamwear/19_4599512337846398848.jpg)（736×1104 px — 賽車運動夾克袖線與撞色分割）
  - [10_AVIREX_Teamwear / 10_44754590042471881.jpg](../06_Pinterest_Element_References/10_PitCrew_AVIREX_Teamwear/10_44754590042471881.jpg)（736×1302 px — 維修站工裝多口袋機能層次）
  - [01_Cropped_Jacket / 07_719590846732672774.jpg](../06_Pinterest_Element_References/01_Cropped_Racing_Jacket/07_719590846732672774.jpg)（736×1386 px — 短款機能賽車外套比例）
  - [01_Cropped_Jacket / 14_4599019733064694016.jpg](../06_Pinterest_Element_References/01_Cropped_Racing_Jacket/14_4599019733064694016.jpg)（736×1104 px — 機車夾克＋領帶＋腰帶造型搭配）
  - [05_Sleeves_Gloves / 15_1152006779696895739.jpg](../06_Pinterest_Element_References/05_Detached_Sleeves_Gloves/15_1152006779696895739.jpg)（736×1308 px — 袖套/手套撞色與拼接線參考）

---

### 5. 機器人裝甲貼紙 & 痛機拉花（Robot Armor Decals & A5 Sticker Sheet）
- **設計重點**：將 GT3 賽車痛車塗裝「模組化拆解」為適合機器人護甲、雲台側蓋、筆電與工具箱之斜條紋拉花、贊助商標語、警告箭頭與角色局部切塊（嚴格避讓裁判系統發光燈條）。
- **官方戰車拉花參考（`04_GSR_Official_Racing_Suits`）**：
  - [GSR_2025_WF_Car_Supporters_2.jpg](../04_GSR_Official_Racing_Suits/GSR_2025_WF_Car_Supporters_2.jpg)（1280×853 px — 2025 痛車車身潑漆撞色拉花實景）
  - [GSR_2018_Car00_AMG_GT3_Livery.jpg](../04_GSR_Official_Racing_Suits/GSR_2018_Car00_AMG_GT3_Livery.jpg)（1280×853 px — Spa 24H 00 號 AMG GT3 經典流線拉花）
  - [GSR_2018_Supporters_WF_Car_Costume.jpg](../04_GSR_Official_Racing_Suits/GSR_2018_Supporters_WF_Car_Costume.jpg)（1280×854 px — 車身幾何線條與贊助商貼紙位置）
  - [GSR_2016_Car04_AMG_GT3_Livery.jpg](../04_GSR_Official_Racing_Suits/GSR_2016_Car04_AMG_GT3_Livery.jpg)（800×457 px — 烈焰漸層與 04 號車貼布局）
- **拉花與貼紙元素參考（`03`、`06` & DeathStranding UI）**：
  - [Rmiku2025_rd6.psd](../03_PS_Layered_Costumes/Rmiku2025_rd6.psd)（2069×2883 px — 菅生站原生高清機械臂、通訊耳麥與 4 號袖章符號）
  - [09_FIA_Livery / 08_558235316329554900.jpg](../06_Pinterest_Element_References/09_FIA_Racing_Suit_Livery/08_558235316329554900.jpg)（736×1041 px — 賽用貼布與高對比分割線）
  - [09_FIA_Livery / 11_1150740142341589094.jpg](../06_Pinterest_Element_References/09_FIA_Racing_Suit_Livery/11_1150740142341589094.jpg)（736×736 px — 深藍＋紅雙陣營撞色拉花幾何）
  - 跨目錄工業標籤參考：`E:\DeathStranding-ui-study-README\docs\media\station-cutaway.jpg` 與 `docs\media\research\scan-layers.jpg`（直接參考其工業編號標籤、斜劃警告帶、細線剖面圖示用於機器人外殼技術貼紙）

---

### 6. 隊旗 / 掛布 / A3-A4 宣傳海報（Flag / Tapestry / Poster）
- **設計重點**：遠距 5–15 公尺高辨識度（隊旗採極簡大色塊＋高對比粗字體＋戰隊徽標；掛布與海報則充分展現 2025 望月けい潑漆視覺張力或 15 週年彩虹緞帶）。
- **核心視覺與大構圖參考（`03`、`04` & `06`）**：
  - [RacingMiku_2025_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2025_KV.psd)（2400×2400 px — 隊旗 / 海報高清主視覺基底）
  - [Rmiku2025_06.psd](../03_PS_Layered_Costumes/Rmiku2025_06.psd)（1531×2000 px — 15 週年紀念「Rhapsody」保留官方原透明 Alpha 通道與彩虹緞帶，直向 B2 掛布 / A3 海報構圖絕佳範本）
  - [RacingMiku_2018_KV.psd](../03_PS_Layered_Costumes/RacingMiku_2018_KV.psd)（1131×1600 px — 王者金藍高貴視覺，適合奪冠紀念掛布）
  - [GSR_2020_Drivers_Taniguchi_Kataoka_RacingSuit.jpg](../04_GSR_Official_Racing_Suits/GSR_2020_Drivers_Taniguchi_Kataoka_RacingSuit.jpg)（1280×853 px — 隊員合影宣傳海報視覺重心參考）
  - [08_Props / 11_617063586488476164.jpg](../06_Pinterest_Element_References/08_Props_Wrench_Flag_Megaphone_Staff/11_617063586488476164.jpg)（736×1840 px — 賽旗與長條動勢比例參考）
  - [08_Props / 15_453948837453227464.jpg](../06_Pinterest_Element_References/08_Props_Wrench_Flag_Megaphone_Staff/15_453948837453227464.jpg)（736×1356 px — 旗幟/賽傘面排版參考）

---

### 7. 賽事工作證 & 掛繩（Pit Pass 90×130mm & Lanyard 20×900mm）
- **設計重點**：結合 Super GT 維修區通行證的「大字體角色分級區（`DRIVER` / `ENGINEER` / `PIT CREW` / `MEDIA`）＋ 條碼驗證區」與《死亡擱淺》風格的精密 HUD 技術字體；掛繩結合 2023 真實安全帶織帶語彙與雙面循環編號排版。
- **核心設計參考（`03`、`04`、`06` & DeathStranding UI）**：
  - [Rmiku2025_rd0.psd](../03_PS_Layered_Costumes/Rmiku2025_rd0.psd)（1771×3052 px — 維修站原生高清街頭潮酷造型，直向裁切適配 90×130mm 卡片右上/下角半身）
  - [GSR_2018_WF_Stage_TeamStaff.jpg](../04_GSR_Official_Racing_Suits/GSR_2018_WF_Stage_TeamStaff.jpg)（1280×854 px — GSR 現場工作人員證件與隊服搭配）
  - [04_Harness_Belt / 03_592997475946542541.jpg](../06_Pinterest_Element_References/04_Harness_Seatbelt_Belt/03_592997475946542541.jpg)（736×981 px — ALYX 風格金屬快拆扣具與織帶印刷質感，掛繩插扣極佳參考）
  - [04_Harness_Belt / 17_815644182520070255.jpg](../06_Pinterest_Element_References/04_Harness_Seatbelt_Belt/17_815644182520070255.jpg)（736×1128 px — 機能織帶文字印製與寬度節奏）
  - [04_Harness_Belt / 04_686024955767674031.jpg](../06_Pinterest_Element_References/04_Harness_Seatbelt_Belt/04_686024955767674031.jpg)（736×1104 px — 安全帶卡扣五金細節）
  - 跨目錄 HUD 排版參考：`E:\DeathStranding-ui-study-README\README.md`、`docs\media\end-title.jpg` 與 `docs\media\research\scan-layers.jpg`（建議直接汲取其細線框格、垂直資訊列、紅色掃描標題帶與高辨識等寬編號排布於 Pit Pass 正反面）

---

## 三、快速瀏覽拼圖入口（5×4 Contact Sheets）

設計師需要快速做情緒板（Moodboard）挑選時，可直接開啟 `06_Pinterest_Element_References/contact_sheets/` 之 10 張總覽拼圖（皆已於 [asset_inventory.json](asset_inventory.json) 建立索引）：
- [01 短款賽車夾克](../06_Pinterest_Element_References/contact_sheets/01_Cropped_Racing_Jacket_ContactSheet.png) · [02 緊身衣/胸衣](../06_Pinterest_Element_References/contact_sheets/02_Bodysuit_Leotard_Bustier_ContactSheet.png) · [03 百褶鏤空短裙](../06_Pinterest_Element_References/contact_sheets/03_Pleated_Cutout_Skirt_ContactSheet.png) · [04 安全帶綁帶與扣具](../06_Pinterest_Element_References/contact_sheets/04_Harness_Seatbelt_Belt_ContactSheet.png) · [05 分離袖套與手套](../06_Pinterest_Element_References/contact_sheets/05_Detached_Sleeves_Gloves_ContactSheet.png)
- [06 過膝襪與機甲長靴](../06_Pinterest_Element_References/contact_sheets/06_Stockings_Platform_Mecha_Boots_ContactSheet.png) · [07 競速耳麥與帽飾](../06_Pinterest_Element_References/contact_sheets/07_Headwear_Crown_WitchHat_Headset_ContactSheet.png) · [08 衝擊扳手/賽旗/擴音器](../06_Pinterest_Element_References/contact_sheets/08_Props_Wrench_Flag_Megaphone_Staff_ContactSheet.png) · [09 FIA 賽車服與拉花](../06_Pinterest_Element_References/contact_sheets/09_FIA_Racing_Suit_Livery_ContactSheet.png) · [10 AVIREX 維修站隊服](../06_Pinterest_Element_References/contact_sheets/10_PitCrew_AVIREX_Teamwear_ContactSheet.png)

---

## 四、審核排除清單（低於 400px 之 13 張 Pinterest 縮圖）

以下 13 張圖於 `asset_inventory.json` 中標記為 `is_low_res: true`（`min(width, height) < 400`），請勿直接裁切作印刷素材：
1. `02_Bodysuit_Leotard_Bustier/02_511088257729986999.jpg` (362×467)
2. `02_Bodysuit_Leotard_Bustier/09_602567625181279679.jpg` (375×500)
3. `02_Bodysuit_Leotard_Bustier/13_1150458667292763247.jpg` (236×236)
4. `03_Pleated_Cutout_Skirt/12_986358755869420127.jpg` (392×438)
5. `04_Harness_Seatbelt_Belt/13_1127518456804558439.jpg` (375×375)
6. `04_Harness_Seatbelt_Belt/14_358036239143731416.jpg` (300×300)
7. `04_Harness_Seatbelt_Belt/16_683984262178630414.jpg` (300×300)
8. `04_Harness_Seatbelt_Belt/19_715157615864611387.jpg` (342×386)
9. `05_Detached_Sleeves_Gloves/03_751116044133615823.jpg` (375×534)
10. `07_Headwear_Crown_WitchHat_Headset/09_641692646922705227.jpg` (736×368)
11. `08_Props_Wrench_Flag_Megaphone_Staff/05_865324515881621935.jpg` (283×664)
12. `08_Props_Wrench_Flag_Megaphone_Staff/10_453808099949888749.jpg` (200×400)
13. `08_Props_Wrench_Flag_Megaphone_Staff/12_299348706467838975.jpg` (345×345)

# RoboMaster 2027 900×400mm 鼠標墊 — 24 款「機甲大師」字體選型指南

本實驗室針對 **RoboMaster 2027 超大桌墊（900×400 mm 成品 / 920×420 mm 含 10 mm 出血）**，保留原本備受好評的 **繁體「機甲大師」負空間鏤空拼字詞雲方案**，並依需求將背景 **420 支參賽隊伍與高校名稱字號整體調大約 +28%**（300 DPI 下外區 `68–118 px`、鏤空帶 `62–88 px`，實體桌墊上校名與隊名一目了然），同批渲染 **24 款風格截然不同、全數通過繁體 `機甲大師` 字形與視覺 QA 核驗的字體候選方案**。

> **快速總覽入口**
> - 全景 24 合一對比牆（4 欄分組 × 6 列，`3840×3360 px`）：[ALL_24_Fonts_Master_Grid.png](ALL_24_Fonts_Master_Grid.png)
> - 4 大風格分組高清 3×2 對比表：
>   - [G1 重裝機甲 / 電競粗黑](sheets/sheet_G1_Mecha_Heavy.png)（`#01`–`#06`）
>   - [G2 狂草書法 / 毛筆手寫](sheets/sheet_G2_Calligraphy_Brush.png)（`#07`–`#12`）
>   - [G3 科技賽博 / 工業幾何](sheets/sheet_G3_Tech_Cyber_Geo.png)（`#13`–`#18`）
>   - [G4 經典明朝 / 雜誌排印](sheets/sheet_G4_Serif_Editorial.png)（`#19`–`#24`）
> - 一鍵 300 DPI 工廠檔導出腳本：[render_mousepad_by_font.py](render_mousepad_by_font.py)

---

## 一鍵導出選中字體至工廠級 300 DPI（`10866 × 4961 px`）

選定心儀編號（例如 `#04`）後，在 `font_lab_24` 目錄下執行一行指令，即可原生渲染 **300 DPI 工廠印刷檔（`10866×4961 px` = `920×420 mm` 含 10 mm 出血）** 與 **含裁切／鎖邊安全線校對圖（`Proof_WithGuides.png`）**：

```bash
python render_mousepad_by_font.py --font-id 04
```

- **一次導出多個候選比較**：`python render_mousepad_by_font.py --font-id 04,18,02`
- **查看完整 24 款字體清單與 300 DPI 筆畫補償參數**：`python render_mousepad_by_font.py --list`
- **導出位置**：預設輸出至 `exports_300dpi/<slug>/`（含 `*_300dpi_<slug>_Print.png` 與 `*_Proof_WithGuides.png`），採用已放大字號 `sizes_outer=(68, 76, 84, 94, 106, 118)`、`sizes_band=(62, 68, 74, 80, 88)` 與布面熱昇華提亮色盤（`brightness 0.58..0.96`）。

---

## 900×400mm 布面熱昇華印刷 Top 5 推薦

大尺寸鼠標墊通常採用 **佳績布／細面亂紋布＋高溫熱昇華轉印**，墨水在織物纖維上會產生約 `0.15–0.25 mm` 的微幅滲色。要讓中央的純黑負空間「機甲大師」在 **放大後的校名/隊名詞雲** 中依然清晰醒目、字腔不糊成黑塊，首重「**主幹粗實、字腔通透、輪廓鮮明**」。綜合 24 張實測視覺 QA，最推薦以下 5 款：

| 推薦順位 | 編號與字體 | 風格定位 | 900×400mm 布面熱昇華實印優勢 | 單圖預覽 |
| :---: | :--- | :--- | :--- | :--- |
| **Top 1** | **#04 Noto Sans SC Black (Slanted)**<br>思源超粗斜體（RM電競風） | 重裝電競斜體 | 11° 前傾動勢＋1.06× 橫向展寬，最契合 RoboMaster 賽場速度感；筆畫粗壯均勻且「機」「師」內部開腔通透，布面熱昇華零斷筆、零糊腔，綜合實印表現最穩。 | [04_NotoSansSC_BlackSlant.png](renders/04_NotoSansSC_BlackSlant.png) |
| **Top 2** | **#18 Zen Kaku Gothic New Black**<br>銳利現代工業方黑體 | 現代工業無襯線 | 幾何方正、起收筆如機加工切削般俐落，在 +28% 放大詞雲中負空間輪廓最乾淨銳利，耐看度極高，非常適合作為 2027 賽季官方紀念款。 | [18_ZenKakuGothicNew_Black.png](renders/18_ZenKakuGothicNew_Black.png) |
| **Top 3** | **#02 Reggae One**<br>尖銳戰魂機甲體 | 動漫銳角機甲 | 帶鋒利戰刃切角與視覺張力，經 QA 圓形膨脹補償後，既保留尖刺機甲靈魂，又確保布面轉印不丟失筆鋒，辨識度與熱血氛圍滿分。 | [02_ReggaeOne.png](renders/02_ReggaeOne.png) |
| **Top 4** | **#19 Noto Serif SC Black**<br>思源宋體超粗海報體 | 典藏海報襯線 | 粗細對比莊重大氣，經等比筆畫補強後，明朝橫畫在布面織紋上同樣清晰挺拔，呈現出賽事紀錄片與博物館典藏海報般的高級質感。 | [19_NotoSerifSC_Black.png](renders/19_NotoSerifSC_Black.png) |
| **Top 5** | **#08 Yusei Magic**<br>豪邁粗鋒馬克筆體 | 手寫粗筆熱血風 | 天然粗筆頭結構、零膨脹即可在密排詞雲中一眼辨識，完美避開細書法字在布面上容易斷線的痛點，是書法手寫分組中最穩妥的量產首選。 | [08_YuseiMagic.png](renders/08_YuseiMagic.png) |

> **延伸備選**：偏愛圓角科技潮玩質感可選 **`#17 M PLUS Rounded 1c Black`**；偏好寬銀幕旗艦視覺可選 **`#23 HarmonyOS Sans Bold (Wide)`**；追求極致裝甲壓迫感可選 **`#01 Dela Gothic One`**（注意其「機」「師」內腔極窄，屬於重裝塊面風格）。

---

## 24 款字體分組完整目錄

所有預覽圖皆以 **精準 `920:420` 鼠標墊比例（`3840×1753 px`）**、**相同隨機種子 `seed=2027`**、**RM 2027 官方五色詞雲** 統一渲染，方便純粹橫向對比字體差異。

### G1 · 重裝機甲 / 電競粗黑（`#01`–`#06`）

> 分組 3×2 高清對比表：[sheets/sheet_G1_Mecha_Heavy.png](sheets/sheet_G1_Mecha_Heavy.png)

| 編號 | 英文名稱 | 中文風格說明 | 造型參數 / QA 補償 | 授權 | 4K 單圖預覽 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **#01** | Dela Gothic One | 重裝機甲超粗黑 | 原生超寬極黑塊面（`dilate=0`） | OFL-1.1 | [01_DelaGothicOne.png](renders/01_DelaGothicOne.png) |
| **#02** | Reggae One | 尖銳戰魂機甲體 | QA 圓形膨脹補償（300DPI `17px`） | OFL-1.1 | [02_ReggaeOne.png](renders/02_ReggaeOne.png) |
| **#03** | RocknRoll One | 搖滾鋒芒電競體 | QA 圓形膨脹補償（300DPI `17px`） | OFL-1.1 | [03_RocknRollOne.png](renders/03_RocknRollOne.png) |
| **#04** | Noto Sans SC Black (Slanted) | 思源超粗斜體（RM電競風） | `Black` + `shear 11°` + `wide 1.06×`（300DPI `6px`） | OFL-1.1 | [04_NotoSansSC_BlackSlant.png](renders/04_NotoSansSC_BlackSlant.png) |
| **#05** | Mochiy Pop One | 厚重積木潮玩體 | 圓渾方塊厚筆（`dilate=0`） | OFL-1.1 | [05_MochiyPopOne.png](renders/05_MochiyPopOne.png) |
| **#06** | Potta One | 熱血粗筆動漫體 | 動漫手繪粗筆（`dilate=0`） | OFL-1.1 | [06_PottaOne.png](renders/06_PottaOne.png) |

---

### G2 · 狂草書法 / 毛筆手寫（`#07`–`#12`）

> 分組 3×2 高清對比表：[sheets/sheet_G2_Calligraphy_Brush.png](sheets/sheet_G2_Calligraphy_Brush.png)

| 編號 | 英文名稱 | 中文風格說明 | 造型參數 / QA 補償 | 授權 | 4K 單圖預覽 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **#07** | Yuji Boku | 狂放枯筆毛筆體 | QA 圓形膨脹補償（300DPI `17px`） | OFL-1.1 | [07_YujiBoku.png](renders/07_YujiBoku.png) |
| **#08** | Yusei Magic | 豪邁粗鋒馬克筆體 | 天然粗鋒手寫（`dilate=0`） | OFL-1.1 | [08_YuseiMagic.png](renders/08_YuseiMagic.png) |
| **#09** | LXGW WenKai TC Bold | 霞鶩文楷繁體粗體 | QA 圓形膨脹補償（300DPI `17px`） | OFL-1.1 | [09_LXGWWenKaiTC_Bold.png](renders/09_LXGWWenKaiTC_Bold.png) |
| **#10** | New Tegomin | 手寫筆鋒木刻古風 | QA 圓形膨脹補償（300DPI `23px`） | OFL-1.1 | [10_NewTegomin.png](renders/10_NewTegomin.png) |
| **#11** | Zen Kurenaido | 瀟灑行筆手寫體 | QA 圓形膨脹補償（300DPI `28px`） | OFL-1.1 | [11_ZenKurenaido.png](renders/11_ZenKurenaido.png) |
| **#12** | KaiTi (SimKai) | 經典國風楷書體 | QA 圓形膨脹補償（300DPI `31px`） | Windows System | [12_SimKai_Brush.png](renders/12_SimKai_Brush.png) |

---

### G3 · 科技賽博 / 工業幾何（`#13`–`#18`）

> 分組 3×2 高清對比表：[sheets/sheet_G3_Tech_Cyber_Geo.png](sheets/sheet_G3_Tech_Cyber_Geo.png)

| 編號 | 英文名稱 | 中文風格說明 | 造型參數 / QA 補償 | 授權 | 4K 單圖預覽 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **#13** | DotGothic16 | 16位元像素賽博體 | 方形像素核膨脹（300DPI `28px square`） | OFL-1.1 | [13_DotGothic16.png](renders/13_DotGothic16.png) |
| **#14** | ZCOOL QingKe HuangYou | 慶科黃油窄體科技風 | 加寬字距 + QA 圓形膨脹（300DPI `25px`） | OFL-1.1 | [14_ZCOOLQingKeHuangYou.png](renders/14_ZCOOLQingKeHuangYou.png) |
| **#15** | Train One | 雙線藍圖霓虹機甲體 | 保留雙線空心特徵（300DPI `28px`） | OFL-1.1 | [15_TrainOne.png](renders/15_TrainOne.png) |
| **#16** | Stick | 極簡幾何線條未來體 | 細線幾何等比加粗（300DPI `34px`） | OFL-1.1 | [16_Stick.png](renders/16_Stick.png) |
| **#17** | M PLUS Rounded 1c Black | 工業圓角超粗幾何體 | 圓潤超粗黑（`dilate=0`） | OFL-1.1 | [17_MPLUSRounded1c_Black.png](renders/17_MPLUSRounded1c_Black.png) |
| **#18** | Zen Kaku Gothic New Black | 銳利現代工業方黑體 | 銳角方黑（`dilate=0`） | OFL-1.1 | [18_ZenKakuGothicNew_Black.png](renders/18_ZenKakuGothicNew_Black.png) |

---

### G4 · 經典明朝 / 雜誌排印（`#19`–`#24`）

> 分組 3×2 高清對比表：[sheets/sheet_G4_Serif_Editorial.png](sheets/sheet_G4_Serif_Editorial.png)

| 編號 | 英文名稱 | 中文風格說明 | 造型參數 / QA 補償 | 授權 | 4K 單圖預覽 |
| :---: | :--- | :--- | :--- | :---: | :--- |
| **#19** | Noto Serif SC Black | 思源宋體超粗海報體 | `Black` + QA 圓形膨脹（300DPI `25px`） | OFL-1.1 | [19_NotoSerifSC_Black.png](renders/19_NotoSerifSC_Black.png) |
| **#20** | Shippori Mincho B1 ExtraBold | 高對比文藝明朝特粗 | QA 圓形膨脹（300DPI `31px`） | OFL-1.1 | [20_ShipporiMinchoB1_ExtraBold.png](renders/20_ShipporiMinchoB1_ExtraBold.png) |
| **#21** | Kaisei Decol Bold | 圓點裝飾藝術明朝 | QA 圓形膨脹（300DPI `25px`） | OFL-1.1 | [21_KaiseiDecol_Bold.png](renders/21_KaiseiDecol_Bold.png) |
| **#22** | Zen Old Mincho Black | 經典復刻超粗明朝 | QA 圓形膨脹（300DPI `23px`） | OFL-1.1 | [22_ZenOldMincho_Black.png](renders/22_ZenOldMincho_Black.png) |
| **#23** | HarmonyOS Sans Bold (Wide) | 鴻蒙寬體旗艦雜誌風 | `wide 1.18×` + 輕度膨脹（300DPI `11px`） | HarmonyOS Sans License | [23_HarmonyOS_Wide.png](renders/23_HarmonyOS_Wide.png) |
| **#24** | UD Digi Kyokasho N-B | 高可讀教科書粗體 | `ttc_index=0` + QA 膨脹（300DPI `17px`） | Windows System | [24_UDDigiKyokasho_Bold.png](renders/24_UDDigiKyokasho_Bold.png) |

---

## 印刷規格與技術備忘

- **成品尺寸**：`900 × 400 mm`（常見全覆蓋電競桌墊規格）
- **工廠出血畫布**：`920 × 420 mm` = **`10866 × 4961 px` @ 300 DPI**（四邊各含 `10 mm` = `118 px` 出血）
- **鎖邊安全區**：距最外緣 `30 mm`（`354 px`，即出血 `10 mm` + 內縮鎖邊縫線安全距 `20 mm`），頂部中英文 Slogan 與中央「機甲大師」鏤空主體均嚴格鎖定於安全區內
- **詞雲字號升級**：相較舊版（`52–90 px` / `48–66 px`），新版提升約 +28% 至外區 `68–118 px`、鏤空帶 `62–88 px`，實體桌墊閱讀體驗更清晰
- **字體資料來源**：完整字體路徑與屬性清單見 [fonts_24_manifest.json](fonts_24_manifest.json)

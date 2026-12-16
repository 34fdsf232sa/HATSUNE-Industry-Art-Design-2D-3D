# RoboMaster 2027 4K 機甲大師報名隊伍詞雲海報

本目錄提供 **RoboMaster 2027 賽季官方報名隊伍** 4K（`3840×2160`）結尾詞雲海報與可編輯分層 PSD，忠實延續原片結尾詞雲（`robocon-motion-oss/projects/rm-cut/assets/gen_final.py`）的視覺風格與排版比例，並針對原生 4K 解析度與 2027 完整官方名單進行高精細重製。

## 交付檔案一覽

| 檔案名稱 | 說明 |
| --- | --- |
| `RM2027_WordCloud_4K_3840x2160.png` | 4K（`3840×2160`）8-bit RGB 無損成品圖，可直接用於桌面桌布、簡報主視覺、大螢幕投影或印刷輸出 |
| `RM2027_WordCloud_4K_3840x2160.psd` | 4K（`3840×2160`、300 DPI）分層 Photoshop 原始檔，便於二次調色、排版或合成 |
| `gen_rm2027_wordcloud_4k.py` | 獨立參數化 4K 詞雲生成器（支援固定隨機種子與 Photoshop COM / 純 Python 雙引擎輸出 PSD） |
| `teams_2027.json` | RoboMaster 2027 官方公告整理之 420 支報名隊伍與高校結構化資料 |
| `teams_2027_summary.md` | 2027 報名隊伍來源查核與統計摘要 |

## 視覺與排版規格

- **畫布尺寸**：`3840 × 2160 px`（16:9 原生 4K），純黑底色 `#000000`
- **頂部標語區**：
  - 中文主標：`初心高于胜负，成长胜于输赢`（`HarmonyOS_Sans_SC_Bold.ttf`，`116 pt`，`#F4F4F4`，`y = 160` 水平置中）
  - 英文副標：`EXPERIENCE AND GROWTH MATTER MORE THAN RESULTS`（`JetBrainsMono-Bold.ttf`，`44 pt`，`#D2D2D2 × 0.72`，`y = 336` 水平置中）
- **隊伍詞雲區（`y = 500 .. 2160`）**：
  - 內含 **420 支 2027 官方報名隊伍名稱 + 420 組對應高校／聯隊名稱**（共 `840` 個唯一詞條，皆經 `HarmonyOS_Sans_SC_Bold.ttf` 零缺字驗證）
  - 採用洗牌抽樣（shuffled-deck sampling），確保 2027 賽季所有報名隊伍與高校均勻呈現且不出現相鄰重複詞條
  - 延續 RoboMaster 官方五色系：`#3672DE`（藍）、`#F4F4F4`（白）、`#1D9CFD`（天藍）、`#D2D2D2`（淺灰）、`#12C672`（綠），搭配 `0.42–0.85` 亮度層次變化
  - 中央負空間鏤空字樣：**`機甲大師`**（繁體直立超粗黑體 `NotoSansSC-VF.ttf` Black，逐字中心點鏤空裁切，確保四字輪廓遠近皆清晰銳利）

## PSD 圖層結構（由上而下）

1. `Subtitle_EN` — 英文副標透明圖層
2. `Title_CN` — 中文主標透明圖層
3. `WordCloud_2027_Teams` — 2027 隊伍與高校詞雲透明圖層（含 `機甲大師` 中央鏤空）
4. `BG_Black` — 純黑背景圖層（`#000000`）

## 重新生成與客製化指令

環境需求：Python 3.10+、`Pillow`、`numpy`（選配 `pywin32` + Adobe Photoshop 以使用 Photoshop COM 輸出 PSD，無 Photoshop 時可自動改用內建純 Python PSD 引擎）。

```powershell
# 預設參數重新生成 4K PNG 與分層 PSD（固定隨機種子 2027）
python gen_rm2027_wordcloud_4k.py

# 更換隨機種子重新排列隊伍位置
python gen_rm2027_wordcloud_4k.py --seed 202705

# 僅輸出 PNG（不生成 PSD）
python gen_rm2027_wordcloud_4k.py --psd-engine none

# 不透過 Photoshop，改用純 Python 生成分層 PSD
python gen_rm2027_wordcloud_4k.py --psd-engine python

# 自訂解析度或標語文字
python gen_rm2027_wordcloud_4k.py --width 3840 --height 2160 --cn-slogan "初心高于胜负，成长胜于输赢"
```

# 韓語學習卡

手機韓語學習網站。`docs/` 是做好的網站，GitHub Pages 從 `main` 分支的 `/docs` 發布，入口是 `docs/exo/`。

## 遊戲
`src/game.js`：冒險地圖、關卡、小遊戲、小雞家。`src/app.js`：學習卡、複習、消消樂、錄音、存檔。
關卡由基礎卡片自動分組，關卡進度用第一張卡的編號記錄（`quest`），所以 `content/*.txt` 的順序和 `@daily` 之前的卡不要更動。

## 內容怎麼改
- `content/*.txt`：一行一張卡，欄位用 `|` 分開。`@daily` 之後的是每天自動新增的卡。新內容只加在檔案最後。
- `content/ids.json`：卡片編號，自動產生。不要手改，使用者的進度靠它對應。
- `content/videos.json`：教學影片。`kana` 用卡片編號、`rule` 用規則名稱對應 `{"bv": "BV…", "p": 第幾集, "t": 秒數}`。
- 進度存在使用者瀏覽器的 `localStorage`，鍵是 `<版本 id>:p1`。欄位名稱不要改。

## 重新產生
1. `python3 tools/build.py`：產生網站，並列出缺少的錄音。需要 `opencc-python-reimplemented`。
2. `python3 tools/tts.py`：只錄缺少的句子，再用語音辨識檢查。聲音固定是 Supertonic 2 的 3 號女聲（MIT 授權），不要換。
   模型放在 `~/tts/dl`，從 k2-fsa/sherpa-onnx 的 releases 下載。`retake.py` 會重錄辨識不清楚的，`syllables.py` 處理單音節。
3. 有新字時跑 `python3 tools/fonts.py Jua-Regular.ttf Huninn-Regular.ttf ChillRoundM.ttf GowunDodum-Regular.ttf`（圓體字，都是 OFL 授權），再跑一次 `build.py`。
4. 畫面是夜晚派對加 EXO 星空。夥伴用官方插畫（`tools/art/official/`），`tools/art/winter.py` 只替牠們疊上圍巾、毛帽或手套。`tools/art/night.py <標誌資料夾>` 畫星空、氣球、小物和桌面圖示，並把 EXO 各時期標誌轉成發光圖案（輸出到 `src/art/`）。夥伴和標誌的版權屬於 SM Entertainment，五個超能力標誌是粉絲 jinsuke04 重畫的版本。

## 做新版本
複製 `versions/exo/` 成 `versions/<新名字>/`，換掉 `config.json` 的 `id`、名字、吉祥物、顏色、歌曲，還有 `mascots/` 和兩個圖示，再跑 `build.py`。
新版本會在 `docs/<id>/`，進度用自己的 `id` 分開存。

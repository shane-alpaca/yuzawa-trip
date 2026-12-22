# 日韓旅遊行程網站範本

這個分支只放空白範本，和 `main` 上的行程網站沒有關係。內容都是虛構範例。

- `site/`：要上線的檔案。`index.html` 是版面，`data.js` 是行程資料，`maps/` 放路線圖 webp。
- `tools/check.mjs`：檢查 `data.js`（日期、星期、圖片、方案、網址）。`node tools/check.mjs <site 資料夾>`
- `tools/shots.py`：手機尺寸截圖和換天測試，可以假裝成旅行當天。`python3 tools/shots.py <site> <輸出資料夾> [2027-01-10T15:00]`
- `tools/map.py`：畫一天的路線圖。`python3 tools/map.py <規格.json> <輸出資料夾>`，格式見 `tools/example-map.json`

Python 套件：`pip install matplotlib shapely pillow playwright`

## data.js

欄位說明寫在檔案裡的註解。做新行程時通常只需要改這個檔案，加上 `index.html` 的 `<title>`。

- `id` 每趟都要不同。打勾記錄存在手機瀏覽器裡，同一個 github.io 帳號下的網站共用儲存空間。
- `todo` 的打勾記錄用項目名稱區分，上線後改名稱會讓那一項的勾消失。
- 有 `plans` 的日子不寫 `steps`，每個方案各自有 `steps`、`img`、`route`、`extra`。

## 路線圖規格

- `country`：`jp` 或 `kr`。`main.muni` 是要畫市區町村界線的都道府縣代碼（東京 13、大阪 27、北海道 1）；韓國填任一數字就會畫出全部市郡區。
- `items`：左側清單 `[編號, 類型, 名稱, 說明]`，類型是 `hotel`、`station`、`spot`、`food`、`ski`。
- `main`：`center` 緯度經度、`span` 畫面寬度（經度）、`scale` 比例尺公里數、`stops` 編號點、`legs` 箭頭、`lines` 鐵路線、`ctx` 認路地標、`pref_labels` 縣市名稱。
- `inset`：可省略，放大站點密集的地方。`box` 是在主圖上的 `[x, y, 寬, 高]` 比例。
- 標籤重疊時用 `side`（r/l/t/b）、`off`、`loff` 調整。

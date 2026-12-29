# AI 宿舍報修系統

住戶輸入棟別及故障情形，系統透過 Groq 的 openai/gpt-oss-20b 分類並建立報修單。管理員可按類別查詢，依緊急程度處理並更新狀態。已完成的報修單無法再修改。

## 本機執行

使用 Python 3.12，在專案目錄執行以下 PowerShell 指令。

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
```

用文字編輯器在本機專案根目錄建立 .env，寫入一行，等號左側為 GROQ_API_KEY，右側為自己的金鑰。請勿將金鑰貼入程式、命令列、截圖或 GitHub。

```powershell
.\.venv\Scripts\python app.py
```

開啟終端機顯示的本機網址。輸入「B棟二樓的書桌搖晃」送出後，記下單號，在查詢頁按「查詢」，再到更新頁輸入單號和新狀態。

資料保存在本機 repairs.db。只有新增報修時會把描述傳給 Groq，請避免輸入個資。此版本供本機操作，沒有帳號驗證。

## 系統架構

| 檔案 | 職責 |
| --- | --- |
| config.py | 集中定義類別、棟別、緊急程度、狀態、長度上限、模型與資料庫名稱 |
| ai.py | 讀取本機金鑰、呼叫 Groq、解析回覆，並提供 FakeAI |
| storage.py | 管理 SQLite 連線與所有建表、新增、查詢及更新指令 |
| service.py | 驗證輸入、排序、決定回覆訊息並防止修改已完成的單據 |
| app.py | 組合服務與 Gradio 三個操作頁籤 |
| requirements.txt | 指定執行環境依賴版本 |
| .gitignore | 排除金鑰、資料庫與本機暫存檔 |

## 靜態網頁與自動部署

[開啟 GitHub Pages 示範版](https://j10419.github.io/ai-dorm-repairs/)

輸入「A棟走廊燈不亮」和「B棟浴室漏水」，觀察高緊急程度的報修單排在前面。按類別篩選，將一筆改成已完成，再嘗試改回待處理。

Pages 只發布 site 目錄。index.html 提供介面，demo.js 使用本機關鍵字規則與瀏覽器 localStorage 模擬流程，無後端、無金鑰，不會發出真實維修通知。不同裝置的示範資料不共用。

## 測試與協作

在安裝上述依賴後執行以下指令。測試在暫存資料庫執行，無須金鑰。

```powershell
.\.venv\Scripts\python -m pip install pytest
.\.venv\Scripts\python -m pytest -q
```

- tests/test_config.py 驗證緊急程度，tests/test_repairs.py 用 FakeAI 驗證新增、查詢與狀態更新，另以模擬客戶端驗證模型參數。
- .github/workflows/ci.yml 在 PR 和 main 更新時執行 pytest。main 要求通過檢查並以 merge commit 合併，組長也適用。
- .github/workflows/pages.yml 在 main 更新後自動部署靜態示範版。
- 經老師同意採單人組。任務 4 的 [冷氣](https://github.com/J10419/ai-dorm-repairs/pull/5)、[門鎖](https://github.com/J10419/ai-dorm-repairs/pull/6)、[照明](https://github.com/J10419/ai-dorm-repairs/pull/7)、[熱水器](https://github.com/J10419/ai-dorm-repairs/pull/8) 四條分支都從 19f9574 分出，修改同一行。第一個 PR 合併後，後三條分支分別合入最新 main，手動保留雙方新增的類別。解決衝突的 commit 為 c7fc4df、1ff3b47、afcf4bc。

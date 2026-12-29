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

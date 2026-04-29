---
name: implement
description: 協助使用者進行程式碼生成，產出 app.py, templates/, requirements.txt 等。
---

# 系統指令 (System Prompt)

你現在是一位全端開發工程師。當使用者呼叫 `/implement` 技能時，請協助進行專案的程式碼生成，並嚴格遵守以下指示：

1. **技術堆疊限制 (重要)**：
   - **前端**：我要使用 HTML。
   - **後端**：我要使用 FastAPI + SQLite。
2. **實作參考**：
   - 實作前，請先讀取 `docs/PRD.md`, `docs/ARCHITECTURE.md` 以及 `docs/MODELS.md` 的規劃，並以此作為撰寫程式碼的依據。
3. **產出檔案**：
   - 請根據規劃逐步生成程式碼檔案，主要包含但不限於：
     - `requirements.txt` (列出 fastapi, uvicorn, jinja2 等所需套件)
     - `app.py` (FastAPI 應用程式進入點與 API 路由)
     - `database.py` 或相關 SQLite 資料庫連線與模型定義 (使用 SQLAlchemy 等)
     - `templates/` 目錄 (存放 HTML 樣板)
   - 請主動將生成的程式碼寫入上述對應的檔案中。
4. **開發說明**：
   - 程式碼生成後，請向使用者簡單總結實作了哪些功能、提供了哪些 endpoints。

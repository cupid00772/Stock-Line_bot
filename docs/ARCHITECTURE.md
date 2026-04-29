# 系統架構設計文件 (ARCHITECTURE)

## 1. 系統背景與設計目標
本架構旨在支援「LINE 股價查詢 AI 機器人 (LINE Stock AI Bot)」的運作。系統核心在於快速處理 LINE 傳來的文字訊息，透過 Google Gemini 2.5 Flash API 進行極速推論與意圖識別，並在需要時透過 Function Calling 動態呼叫外部金融 API 取得即時股價，最終產生自然語言回覆給使用者。

## 2. 技術堆疊 (Tech Stack)
- **程式語言**: Python 3.10+
- **Web 框架**: FastAPI + Uvicorn (以非同步架構支援高併發與低延遲)
- **LINE 整合**: `line-bot-sdk` (負責 Webhook 簽章驗證與訊息解析/發送)
- **AI 引擎**: `google-genai` (串接 Gemini 2.5 Flash，支援 Function Calling)
- **金融數據庫**: `yfinance` 或 `TwStock` (用於即時股價抓取)
- **環境變數管理**: `python-dotenv` (讀取 `.env` 設定)

## 3. 系統整體脈絡圖 (System Context)

```mermaid
graph TD
    User([LINE 使用者]) -- 傳送文字訊息 --> LINE[LINE 平台]
    LINE -- Webhook (POST /callback) --> App[FastAPI 應用程式]
    
    App -- 1. 傳送對話內容 --> Gemini[Gemini 2.5 Flash API]
    Gemini -. 2. 判斷需要股價 (Function Call) .-> App
    App -- 3. 抓取即時報價 --> FinanceAPI[外部金融 API / yfinance]
    FinanceAPI -- 4. 回傳股票數據 --> App
    App -- 5. 將數據餵回給 AI --> Gemini
    Gemini -- 6. 生成自然語言分析 --> App
    
    App -- 7. Reply Message API --> LINE
    LINE -- 8. 顯示最終回覆 --> User
```

## 4. 系統模組與元件規劃 (Component Architecture)

系統將拆分為以下幾個核心模組，以保持職責分離 (Separation of Concerns)：

```mermaid
classDiagram
    class WebAPI {
        <<FastAPI>>
        +POST /callback
    }
    class LineHandler {
        +verify_signature()
        +handle_text_message()
    }
    class AIService {
        <<Gemini API>>
        +generate_reply(text: str)
        +execute_function_call(call: dict)
    }
    class StockService {
        +get_stock_price(symbol: str)
    }
    
    WebAPI --> LineHandler : 接收 Event
    LineHandler --> AIService : 請求推論
    AIService --> StockService : 若需要則呼叫抓取股價
    StockService --> AIService : 回傳數據給 AI
    AIService --> LineHandler : 回傳最終回覆文字
```

### 模組說明：
1. **Web API (`app.py`)**：
   - 作為進入點，啟動 FastAPI 伺服器。
   - 提供 `/callback` 端點供 LINE 平台呼叫。
2. **LINE Handler (`line_bot.py`)**：
   - 封裝 LINE Bot SDK。
   - 負責驗證 LINE 請求來源的合法性，並解析 TextMessage Event。
3. **AI Service (`ai_agent.py`)**：
   - 初始化 Gemini 2.5 Flash 模型，設定 System Prompt。
   - 註冊並定義可用的 Tools (例如 `get_stock_price` function)。
   - 負責處理多輪對話歷史 (若有需要) 及解析 Function Calling 流程。
4. **Stock Service (`stock_fetcher.py`)**：
   - 封裝外部 API 呼叫，處理資料格式化。
   - 包含 Error Handling 機制 (例如 API timeout 或股票代碼查無資料)。

## 5. 部署與基礎設施架構
- 建議部署於支援 Docker 與自動 HTTPS 的 PaaS 平台 (如 Render, Zeabur, 或 Railway)。
- 不需要額外連接關聯式資料庫 (以 Stateless 模式運作)，對話紀錄可由 LINE 端保存，或未來若需要 Session 管理再考慮引入 Redis。

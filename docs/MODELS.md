# 資料模型設計文件 (MODELS)

## 1. 設計考量
依據系統架構設計 (ARCHITECTURE)，目前的 LINE 股價查詢機器人採**無狀態 (Stateless)** 運作，主要依賴 LINE 平台保存對話紀錄，並且直接即時查詢外部金融 API，因此**系統初期不需建置關聯式資料庫 (RDBMS)**。

然而，為了確保系統內部的資料傳遞結構清晰，並為未來擴充 (如：儲存使用者自選股清單、查詢紀錄分析) 做準備，我們定義了以下系統內部的核心資料結構 (Data Schemas/Models)，主要會以 Pydantic Models 在 Python 程式碼中實作。

## 2. 核心資料模型結構

### 2.1 股票資訊模型 (StockInfo)
用於封裝從外部金融 API (如 `yfinance`) 取得的股價數據，確保傳遞給 AI 進行分析時資料格式一致。

| 欄位名稱 | 型態 | 說明 | 範例 |
| --- | --- | --- | --- |
| `symbol` | String | 股票代號 | `2330.TW` |
| `name` | String | 股票名稱 (可選) | `台積電` |
| `current_price` | Float | 即時/最新收盤價格 | `800.0` |
| `open_price` | Float | 開盤價 | `795.0` |
| `high_price` | Float | 最高價 | `805.0` |
| `low_price` | Float | 最低價 | `790.0` |
| `volume` | Integer | 交易量 | `45000` |
| `last_updated` | Datetime | 資料更新時間 | `2026-04-29T09:30:00` |

### 2.2 用戶查詢紀錄模型 (QueryLog) - *未來擴充用*
若未來需要分析用戶行為或限制 API 呼叫次數 (Rate Limiting)，可將此資料寫入 SQLite 或 MongoDB。

| 欄位名稱 | 型態 | PK/FK | 說明 |
| --- | --- | --- | --- |
| `id` | UUID | PK | 日誌唯一識別碼 |
| `user_id` | String | Index | LINE User ID |
| `query_text`| String | | 用戶原始輸入訊息 |
| `intent` | String | | 意圖分類 (如: `stock_query`, `general_chat`) |
| `symbol` | String | | 辨識出的股票代號 (若有) |
| `timestamp` | Datetime | | 查詢發生的時間 |

### 2.3 用戶設定模型 (UserPreference) - *未來擴充用*
若未來加入「自選股訂閱推播」功能，所需的資料結構。

| 欄位名稱 | 型態 | PK/FK | 說明 |
| --- | --- | --- | --- |
| `user_id` | String | PK | LINE User ID |
| `favorites` | List[String]| | 使用者追蹤的股票代號清單 (如 `['2330.TW', 'AAPL']`) |
| `notify_time`| Time | | 每日盤前/盤後推播時間 |

## 3. 實體關聯圖 (ER Diagram)
*註：此為假設未來引入資料庫後的關聯架構，呈現未來擴展的可能性。*

```mermaid
erDiagram
    UserPreference ||--o{ QueryLog : "generates"
    UserPreference {
        string user_id PK
        string[] favorites
        time notify_time
    }
    QueryLog {
        uuid id PK
        string user_id FK
        string query_text
        string intent
        string symbol
        datetime timestamp
    }
    StockInfo {
        string symbol PK
        string name
        float current_price
        datetime last_updated
    }
    QueryLog }o--o| StockInfo : "queries"
```

## 4. 實作指引
在 FastAPI 中，這些模型將透過 `pydantic.BaseModel` 實作，作為資料驗證 (Data Validation) 與序列化 (Serialization) 的標準。這確保了從金融 API 抓取進來的雜亂資料，在傳遞給 Gemini API 之前，能保持嚴謹的一致性。

import os
from dotenv import load_dotenv
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse
from fastapi.templating import Jinja2Templates
from pyngrok import ngrok
import threading

# 載入環境變數
load_dotenv()

# LINE Bot SDK v3
from linebot.v3 import WebhookHandler
from linebot.v3.exceptions import InvalidSignatureError
from linebot.v3.messaging import (
    Configuration,
    ApiClient,
    MessagingApi,
    ReplyMessageRequest,
    TextMessage
)
from linebot.v3.webhooks import (
    MessageEvent,
    TextMessageContent
)

# 匯入自訂模組
from ai_agent import process_user_query
from database import SessionLocal, QueryLog

app = FastAPI()
templates = Jinja2Templates(directory="templates")

@app.on_event("startup")
async def startup_event():
    if os.environ.get("USE_NGROK", "true").lower() == "true":
        port = int(os.environ.get("PORT", 8000))
        public_url = ngrok.connect(port).public_url
        print("="*60)
        print(f"🚀 ngrok tunnel established: {public_url}")
        print(f"👉 請將以下網址貼到 LINE Developers Console -> Webhook URL:")
        print(f"   {public_url}/callback")
        print("="*60)

# 從環境變數讀取 LINE 憑證
LINE_CHANNEL_ACCESS_TOKEN = os.environ.get("LINE_CHANNEL_ACCESS_TOKEN", "")
LINE_CHANNEL_SECRET = os.environ.get("LINE_CHANNEL_SECRET", "")

configuration = Configuration(access_token=LINE_CHANNEL_ACCESS_TOKEN)
handler = WebhookHandler(LINE_CHANNEL_SECRET)

@app.get("/", response_class=HTMLResponse)
async def read_root(request: Request):
    """前端儀表板"""
    return templates.TemplateResponse("index.html", {"request": request})

@app.post("/callback")
async def callback(request: Request):
    """LINE Webhook 進入點"""
    signature = request.headers.get("X-Line-Signature")
    if not signature:
        raise HTTPException(status_code=400, detail="Missing signature")
        
    body = await request.body()
    body_str = body.decode("utf-8")

    try:
        # 同步驗證簽章與派發事件 (內部耗時任務將交由 Thread 處理)
        handler.handle(body_str, signature)
    except InvalidSignatureError:
        print("❌ 簽章驗證失敗！請檢查 .env 檔案中的 LINE_CHANNEL_SECRET 是否正確。")
        raise HTTPException(status_code=400, detail="Invalid signature")

    return "OK"

# 定義接收到訊息時的行為
@handler.add(MessageEvent, message=TextMessageContent)
def handle_message(event):
    # 將實際的 AI 處理與回覆丟到背景 Thread 執行，避免阻塞 Webhook 導致 LINE timeout
    threading.Thread(target=background_process_and_reply, args=(event,)).start()

def background_process_and_reply(event):
    user_id = event.source.user_id
    user_msg = event.message.text
    
    # 1. 呼叫 AI 進行推論 (耗時操作，現在在背景執行，不會阻斷 Webhook)
    ai_reply_text = process_user_query(user_msg)
    
    # 2. 紀錄至資料庫
    try:
        db = SessionLocal()
        log = QueryLog(user_id=user_id, query_text=user_msg, intent="stock_or_chat")
        db.add(log)
        db.commit()
    except Exception as e:
        print(f"DB Error: {e}")
    finally:
        db.close()
    
    # 3. 回覆訊息 (v3 寫法)
    try:
        with ApiClient(configuration) as api_client:
            line_bot_api = MessagingApi(api_client)
            line_bot_api.reply_message_with_http_info(
                ReplyMessageRequest(
                    reply_token=event.reply_token,
                    messages=[TextMessage(text=ai_reply_text)]
                )
            )
    except Exception as e:
        print(f"Reply Error: {e}")

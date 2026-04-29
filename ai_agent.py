import os
import json
from google import genai
from google.genai import types
from stock_fetcher import get_stock_price

# 初始化 Gemini Client
GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
client = genai.Client(api_key=GEMINI_API_KEY) if GEMINI_API_KEY else None

# 定義給 Gemini 呼叫的 function (tool)
get_stock_price_tool = types.FunctionDeclaration(
    name="get_stock_price",
    description="取得指定股票的即時股價、開盤價、最高最低價等資訊",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "symbol": types.Schema(
                type=types.Type.STRING,
                description="股票代號，例如台積電是 '2330'，蘋果是 'AAPL'"
            )
        },
        required=["symbol"]
    )
)

tool = types.Tool(function_declarations=[get_stock_price_tool])

def process_user_query(query_text: str) -> str:
    """
    使用 Gemini 2.5 Flash 處理使用者對話，若需要查股價會自動觸發 function calling
    """
    if not client:
        return "系統未設定 Gemini API Key，無法提供服務。"

    # 設定 System Instruction
    system_instruction = (
        "你是一個專業、親切的 LINE 股價查詢機器人。"
        "當使用者詢問股價時，請使用 get_stock_price 工具查詢，並將結果整理成易讀的格式回覆。"
        "若為一般閒聊或理財知識，請提供客觀建議。"
        "重要：所有提供股價或市場分析的回覆末端，必須加上免責聲明：「以上資訊僅供參考，不構成任何投資建議。」"
    )

    try:
        response = client.models.generate_content(
            model='gemini-2.5-flash',
            contents=query_text,
            config=types.GenerateContentConfig(
                tools=[tool],
                system_instruction=system_instruction,
                temperature=0.2
            )
        )
        
        # 檢查是否觸發 Function Call
        if response.function_calls:
            for function_call in response.function_calls:
                if function_call.name == "get_stock_price":
                    args = function_call.args
                    symbol = args.get("symbol")
                    
                    # 執行實際的 API 抓取
                    stock_data = get_stock_price(symbol)
                    
                    # 將結果回傳給 Gemini 讓它產生最終回覆
                    final_response = client.models.generate_content(
                        model='gemini-2.5-flash',
                        contents=[
                            query_text,
                            response.candidates[0].content,
                            types.Part.from_function_response(
                                name="get_stock_price",
                                response={"result": stock_data}
                            )
                        ],
                        config=types.GenerateContentConfig(
                            system_instruction=system_instruction,
                            temperature=0.2
                        )
                    )
                    return final_response.text
        
        # 若未觸發 Function Call，直接回傳文字
        return response.text
        
    except Exception as e:
        print(f"Gemini API Error: {e}")
        return "抱歉，目前 AI 伺服器有點忙碌，請稍後再試。"

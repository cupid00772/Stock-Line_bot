import yfinance as yf

def get_stock_price(symbol: str) -> dict:
    """
    獲取指定股票的即時價格與相關資訊
    """
    try:
        # 加上 .TW 處理台股代號，若已有後綴則不加 (簡單邏輯)
        if symbol.isdigit() and len(symbol) == 4:
            query_symbol = f"{symbol}.TW"
        else:
            query_symbol = symbol
            
        ticker = yf.Ticker(query_symbol)
        data = ticker.fast_info
        
        return {
            "symbol": query_symbol,
            "current_price": round(data.last_price, 2),
            "open_price": round(data.open, 2) if hasattr(data, 'open') else None,
            "high_price": round(data.day_high, 2) if hasattr(data, 'day_high') else None,
            "low_price": round(data.day_low, 2) if hasattr(data, 'day_low') else None,
            "volume": data.last_volume if hasattr(data, 'last_volume') else None
        }
    except Exception as e:
        print(f"Error fetching stock {symbol}: {e}")
        return {"error": f"無法取得 {symbol} 的股價資訊，請確認代號是否正確。"}

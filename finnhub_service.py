import yfinance as yf
import datetime

def get_stock_quote(symbol):
    try:
        ticker = yf.Ticker(symbol)
        data = ticker.history(period="1d")
        if data.empty:
            return None
        current = float(data["Close"].iloc[-1])
        open_price = float(data["Open"].iloc[-1])
        high = float(data["High"].iloc[-1])
        low = float(data["Low"].iloc[-1])
        previous_close = float(ticker.info["previousClose"])

        return {
            "c": current,
            "o": open_price,
            "h": high,
            "l": low,
            "pc": previous_close
        }

    except Exception as e:
        print(e)
        return None

def get_company_profile(symbol):
    try:
        import yfinance as yf
        ticker = yf.Ticker(symbol)
        info = ticker.get_info()

        market_cap = info.get("marketCap")
        formatted_market_cap = None
        if market_cap:
            if market_cap >= 1_000_000_000_000:
                formatted_market_cap = f"{market_cap/1_000_000_000_000:.2f} Trillion"
            elif market_cap >= 1_000_000_000:
                formatted_market_cap = f"{market_cap/1_000_000_000:.2f} Billion"
            elif market_cap >= 1_000_000:
                formatted_market_cap = f"{market_cap/1_000_000:.2f} Million"
            else:
                formatted_market_cap = str(market_cap)

        return {
            "name": info.get("longName"),
            "industry": info.get("industry"),
            "sector": info.get("sector"),
            "country": info.get("country"),
            "marketCap": market_cap,
            "marketCapFormatted": formatted_market_cap,
            "website": info.get("website"),
            "employees": info.get("fullTimeEmployees"),
            "currency": info.get("currency")
        }

    except Exception as e:

        print(e)

        return None

def get_historical_price(symbol, date):
    try:
        start = datetime.datetime.strptime(date, "%Y-%m-%d")
        end = start + datetime.timedelta(days=7)
        ticker = yf.Ticker(symbol)
        data = ticker.history(start=start, end=end)
        if data.empty:
            return None
        return float(data["Close"].iloc[0])

    except Exception as e:
        print(e)
        return None
    

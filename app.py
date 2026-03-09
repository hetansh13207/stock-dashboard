import requests
from config import NEWS_API_KEY
from models import db, Portfolio, Transaction
from flask import Flask, render_template, request, redirect
from finnhub_service import get_stock_quote, get_company_profile, get_historical_price

app = Flask(__name__)

app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///trading.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db.init_app(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/analyze", methods=["POST"])
def analyze():
    symbol = request.form["symbol"].strip().upper()
    quote = get_stock_quote(symbol)
    # if stock not found
    if quote is None:
        return render_template(
            "index.html",
            error="Stock symbol not found. Please enter a valid stock."
        )

    current = quote["c"]
    previous = quote["pc"]
    change = round(current - previous, 2)
    percent_change = 0
    if previous != 0:
        percent_change = round((change / previous) * 100, 2)
    profile = get_company_profile(symbol)

    return render_template(
        "dashboard.html",
        symbol=symbol,
        quote=quote,
        change=change,
        percent_change=percent_change,
        profile=profile
    )

@app.route("/trade")
def trade():
    return render_template("trading.html")

@app.route("/buy", methods=["POST"])
def buy_stock():

    symbol = request.form["symbol"].upper()
    shares = int(request.form["shares"])
    date = request.form["date"]

    price = get_historical_price(symbol, date)

    if price is None:
        return render_template(
            "trading.html",
            error="Invalid stock symbol or historical data not available."
        )
    # check if stock already exists
    existing_stock = Portfolio.query.filter_by(symbol=symbol).first()

    if existing_stock:
        total_shares = existing_stock.shares + shares
        new_avg_price = (
            (existing_stock.buy_price * existing_stock.shares) +
            (price * shares)
        ) / total_shares
        existing_stock.shares = total_shares
        existing_stock.buy_price = new_avg_price

    else:
        new_stock = Portfolio(
            symbol=symbol,
            shares=shares,
            buy_price=price,
            buy_date=date
        )

        db.session.add(new_stock)

    # save transaction history
    transaction = Transaction(
        symbol=symbol,
        shares=shares,
        price=price,
        trade_type="BUY",
        date=date
    )

    db.session.add(transaction)
    db.session.commit()

    return redirect("/portfolio")

@app.route("/portfolio")
def portfolio():
    import yfinance as yf
    holdings = Portfolio.query.all()
    portfolio_data = []
    total_profit_inr = 0
    # live USD → INR rate
    usd_inr_rate = yf.Ticker("USDINR=X").history(period="1d")["Close"].iloc[-1]

    for stock in holdings:
        quote = get_stock_quote(stock.symbol)
        profile = get_company_profile(stock.symbol)
        currency = profile["currency"] if profile else ""

        if quote is None:
            current_price = None
            profit = None
            profit_inr = 0

        else:
            current_price = quote["c"]
            investment = stock.buy_price * stock.shares
            current_value = current_price * stock.shares
            profit = current_value - investment
            # convert profit to INR if USD stock
            if currency == "USD":
                profit_inr = profit * usd_inr_rate
            else:
                profit_inr = profit
            total_profit_inr += profit_inr

        portfolio_data.append({
            "id": stock.id,
            "symbol": stock.symbol,
            "shares": stock.shares,
            "buy_price": stock.buy_price,
            "buy_date": stock.buy_date,
            "currency": currency,
            "current_price": current_price,
            "profit": profit,
            "profit_inr": profit_inr
        })

    return render_template(
        "portfolio.html",
        portfolio=portfolio_data,
        total_profit_inr=total_profit_inr,
        usd_inr_rate=usd_inr_rate
    )

@app.route("/delete/<int:id>")
def delete_stock(id):

    stock = Portfolio.query.get_or_404(id)
    db.session.delete(stock)
    db.session.commit()

    return redirect("/portfolio")

@app.route("/news")
def index():
    query = request.args.get("query", "latest")
    url = f"https://newsapi.org/v2/everything?q={query}&apiKey={NEWS_API_KEY}"
    response = requests.get(url)
    news_data = response.json()

    articles = news_data.get('articles', [])

    return render_template("news.html", articles=articles, query=query)

if __name__ == "__main__":
    with app.app_context():
        db.create_all()
    app.run(debug=True)

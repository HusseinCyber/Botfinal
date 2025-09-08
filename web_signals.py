from flask import Flask, render_template_string
import pandas as pd
import requests
import ta

app = Flask(__name__)

pairs = ["EURUSDT", "GBPUSDT", "USDJPY", "AUDUSDT", "BTCUSDT", "ETHUSDT"]

def get_candles(symbol="EURUSDT", interval="1m", limit=100):
    url = f"https://api.binance.com/api/v3/klines?symbol={symbol}&interval={interval}&limit={limit}"
    resp = requests.get(url, timeout=10)
    data = resp.json()
    df = pd.DataFrame(data, columns=[
        "timestamp","open","high","low","close","volume",
        "c1","c2","c3","c4","c5","c6"
    ])
    df["close"] = df["close"].astype(float)
    return df

def analyze(df):
    df['rsi'] = ta.momentum.RSIIndicator(df['close'], window=14).rsi()
    df['ema_fast'] = ta.trend.EMAIndicator(df['close'], window=9).ema_indicator()
    df['ema_slow'] = ta.trend.EMAIndicator(df['close'], window=21).ema_indicator()
    macd_ind = ta.trend.MACD(df['close'])
    df['macd'] = macd_ind.macd()
    df['macd_signal'] = macd_ind.macd_signal()
    latest = df.iloc[-1]

    score = 0
    if latest['rsi'] < 30: score += 1
    if latest['rsi'] > 70: score -= 1
    if latest['ema_fast'] > latest['ema_slow']: score += 1
    if latest['ema_fast'] < latest['ema_slow']: score -= 1
    if latest['macd'] > latest['macd_signal']: score += 1
    if latest['macd'] < latest['macd_signal']: score -= 1

    if score >= 2:
        return "CALL", score
    elif score <= -2:
        return "PUT", score
    else:
        return "NO_TRADE", score

@app.route("/")
def index():
    results = []
    for p in pairs:
        try:
            df = get_candles(p, "1m", 120)
            signal, score = analyze(df)
            results.append((p, signal, score))
        except:
            pass

    results.sort(key=lambda x: abs(x[2]), reverse=True)
    best = results[0] if results else ("N/A", "N/A", 0)

    template = """
    <html>
    <head>
        <meta charset="utf-8">
        <title>إشارات التداول</title>
        <style>
            body { font-family: Arial; background:#0b0f14; color:#eee; text-align:center; }
            table { margin:auto; border-collapse: collapse; width:60%; }
            th, td { border:1px solid #555; padding:8px; }
            th { background:#222; }
            .CALL { color: #00ff88; font-weight:bold; }
            .PUT { color: #ff4444; font-weight:bold; }
            .NO_TRADE { color: #aaa; }
            .best { font-size: 1.4em; margin:20px; }
        </style>
    </head>
    <body>
        <h1>📊 إشارات التداول</h1>
        <div class="best">🔥 أفضل صفقة الآن: <b>{{best[0]}}</b> → 
        <span class="{{best[1]}}">{{best[1]}}</span> (Score {{best[2]}})</div>
        <table>
            <tr><th>الزوج</th><th>التوقع</th><th>Score</th></tr>
            {% for r in results %}
            <tr>
                <td>{{r[0]}}</td>
                <td class="{{r[1]}}">{{r[1]}}</td>
                <td>{{r[2]}}</td>
            </tr>
            {% endfor %}
        </table>
        <p>🔄 حدّث الصفحة لتشوف آخر الإشارات</p>
    </body>
    </html>
    """
    return render_template_string(template, results=results, best=best)

if __name__ == "__main__":
    # Railway uses PORT env var
    import os
    port = int(os.environ.get("PORT", 5000))
    app.run(debug=True, host="0.0.0.0", port=port)
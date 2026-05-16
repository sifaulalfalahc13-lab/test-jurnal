from flask import Flask, jsonify
from flask_cors import CORS

# Optional sentiment dependency.
# If not installed, we fall back to keyword-based scoring.
try:
    from textblob import TextBlob  # type: ignore
except Exception:
    TextBlob = None

app = Flask(__name__)
CORS(app)  # allow all origins (suitable for local dev)


def simulate_latest_trading_news():
    # In production you would scrape or call a news API.
    # For now, we provide deterministic samples.
    return [
        {
            "title": "Gold rises as U.S. dollar weakens",
            "source": "FX News (simulated)",
            "url": "https://example.com/gold-usd-weakness",
        },
        {
            "title": "Stocks slide on risk-off sentiment",
            "source": "Market Update (simulated)",
            "url": "https://example.com/stocks-slide-risk-off",
        },
    ]


def analyze_sentiment_simple(text: str) -> dict:
    """Return: {status: 'Bullish'|'Bearish', score: float[0..1], summary: str}"""
    t = (text or "").strip()

    bullish_keywords = [
        "rise", "rises", "rally", "surge", "bullish", "gain", "gains", "up", "upside",
        "weakens", "weak", "support", "breakout", "recover", "rebound", "optimist",
    ]
    bearish_keywords = [
        "fall", "falls", "slip", "slips", "drop", "drops", "down", "downside",
        "bearish", "risk-off", "risk off", "weakening", "weak", "weakness", "selloff",
        "plunge", "decline", "warning", "concern",
    ]

    lower = t.lower()
    bull_hits = sum(1 for k in bullish_keywords if k in lower)
    bear_hits = sum(1 for k in bearish_keywords if k in lower)

    # If TextBlob is available, lightly combine it with keyword logic.
    tb_score = None
    if TextBlob is not None and t:
        try:
            tb = TextBlob(t)
            # TextBlob polarity is usually in [-1..1]
            tb_score = float(tb.sentiment.polarity)
        except Exception:
            tb_score = None

    # Keyword-derived score baseline
    total_hits = bull_hits + bear_hits
    if total_hits == 0:
        # neutral-ish -> decide with TB if available else default Bearish at low confidence
        if tb_score is not None:
            status = "Bullish" if tb_score >= 0 else "Bearish"
            score = min(max(abs(tb_score), 0.05), 1.0)
        else:
            status = "Bullish"  # optimistic default
            score = 0.5
    else:
        if bull_hits >= bear_hits:
            status = "Bullish"
            score = bull_hits / total_hits
        else:
            status = "Bearish"
            score = bear_hits / total_hits

        # Blend in TextBlob if available (weighted 70/30)
        if tb_score is not None:
            tb_as_prob = min(max((tb_score + 1) / 2, 0.0), 1.0)  # map [-1..1] -> [0..1]
            if status == "Bullish":
                score = 0.7 * score + 0.3 * tb_as_prob
            else:
                score = 0.7 * score + 0.3 * (1 - tb_as_prob)

    score = float(min(max(score, 0.01), 0.99))

    # Craft summary
    if status == "Bullish":
        summary = "Pasar menunjukkan bias positif: sentimen mendukung kenaikan meski tetap perhatikan volatilitas."
    else:
        summary = "Pasar menunjukkan bias negatif: tekanan jual dominan, peluang pullback tetap ada namun hati-hati." 

    return {"status": status, "score": round(score, 2), "summary": summary}


@app.get("/get-sentiment")
def get_sentiment():
    news_items = simulate_latest_trading_news()
    # Combine headlines into a single text blob for analysis
    combined = " ".join([n.get("title", "") for n in news_items]).strip()

    result = analyze_sentiment_simple(combined)
    # Ensure exact output schema as requested.
    return jsonify({
        "status": result["status"],
        "score": result["score"],
        "summary": result["summary"],
    })


if __name__ == "__main__":
    # Local dev: http://localhost:5000/get-sentiment
    app.run(host="0.0.0.0", port=5000, debug=True)


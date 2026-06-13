#!/usr/bin/env python3
from flask import Flask, render_template_string, redirect, url_for
import threading
import time
import logging

try:
    import ai_news_fetcher
except Exception:
    ai_news_fetcher = None

app = Flask(__name__)
lock = threading.Lock()
_cache = {"news": None, "updated_at": None, "timestamp": 0}
CACHE_TTL = 60 * 30  # 30 minutes

TEMPLATE = """<!doctype html>
<html lang="vi">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Tin tức AI - Giao diện</title>
  <style>
    body{font-family: -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial; background:#f4f6fb; color:#111}
    .container{max-width:900px;margin:24px auto;padding:16px}
    .header{display:flex;align-items:center;justify-content:space-between}
    .card{background:#fff;border:1px solid #dde2ea;border-radius:10px;padding:16px;margin-top:12px}
    a{color:#1a73e8;text-decoration:none;font-weight:600}
    .meta{color:#666;font-size:0.9rem}
    .controls{display:flex;gap:8px}
    button{padding:8px 12px;border-radius:8px;border:1px solid #cbd5e1;background:#fff;cursor:pointer}
  </style>
</head>
<body>
  <div class="container">
    <div class="header">
      <h1>5 tin AI mới nhất</h1>
      <div class="controls">
        <form method="post" action="/refresh" style="margin:0"><button type="submit">Cập nhật</button></form>
        <form method="get" action="/raw" style="margin:0"><button type="submit">Xem raw</button></form>
      </div>
    </div>
    <div class="meta">Cập nhật: {{ updated_at }}</div>
    {% for item in news %}
      <article class="card">
        <a href="{{ item.link }}" target="_blank" rel="noopener noreferrer">{{ item.title }}</a>
        <div class="meta">{{ item.pub_date }}</div>
        <p>{{ item.description }}</p>
      </article>
    {% endfor %}
    <p class="meta">Trang này lấy dữ liệu từ Google News RSS. Nhấn "Cập nhật" để tải lại.</p>
  </div>
</body>
</html>
"""


def fetch_and_cache(count=5):
    global _cache
    if ai_news_fetcher is None:
        raise RuntimeError("Không thể import ai_news_fetcher. Vui lòng chắc chắn file tồn tại.")

    with lock:
        now = time.time()
        if _cache["news"] and (now - _cache["timestamp"] < CACHE_TTL):
            return _cache["news"], _cache["updated_at"]

        news = ai_news_fetcher.fetch_ai_news(max_items=count)
        updated_at = ai_news_fetcher.get_vn_now().strftime("%Y-%m-%d %H:%M:%S %Z")
        _cache = {"news": news, "updated_at": updated_at, "timestamp": time.time()}
        return news, updated_at


@app.route("/")
def index():
    try:
        news, updated_at = fetch_and_cache(5)
    except Exception as exc:
        logging.exception("Lỗi khi lấy tin")
        news = []
        updated_at = f"Lỗi: {exc}"

    return render_template_string(TEMPLATE, news=news, updated_at=updated_at)


@app.route("/refresh", methods=["POST"])
def refresh():
    try:
        fetch_and_cache(5)
    except Exception:
        pass
    return redirect(url_for("index"))


@app.route("/raw")
def raw():
    try:
        news, updated_at = fetch_and_cache(20)
    except Exception as exc:
        return f"Lỗi: {exc}", 500
    out = f"Tin (raw) - Cập nhật: {updated_at}\n\n"
    for i, item in enumerate(news, 1):
        out += f"{i}. {item.get('title')}\n{item.get('link')}\n{item.get('pub_date')}\n\n"
    return out, 200, {"Content-Type": "text/plain; charset=utf-8"}


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=5000, debug=False)

#!/usr/bin/env python3
import argparse
import datetime
import html
import sys
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
from zoneinfo import ZoneInfo

RSS_URL = (
    "https://news.google.com/rss/search?q=AI%20OR%20artificial%20intelligence&hl=vi&gl=VN&ceid=VN:vi"
)

USER_AGENT = "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"


def get_vn_now() -> datetime.datetime:
    return datetime.datetime.now(ZoneInfo("Asia/Ho_Chi_Minh"))


def fetch_ai_news(max_items: int = 5):
    req = urllib.request.Request(
        RSS_URL,
        headers={
            "User-Agent": USER_AGENT,
            "Accept": "application/rss+xml, application/xml, text/xml, */*; q=0.01",
        },
    )
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            raw_xml = resp.read().decode("utf-8", errors="ignore")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Lỗi HTTP khi lấy RSS tin tức AI: {exc.code} {exc.reason}")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Lỗi kết nối khi lấy tin tức AI: {exc.reason}")

    try:
        root = ET.fromstring(raw_xml)
    except ET.ParseError:
        raise RuntimeError("Không thể phân tích dữ liệu RSS.")

    items = []
    for item in root.findall("./channel/item")[:max_items]:
        title = item.findtext("title", default="Không có tiêu đề").strip()
        link = item.findtext("link", default="").strip()
        pub_date = item.findtext("pubDate", default="").strip()
        description = item.findtext("description", default="").strip()
        items.append(
            {
                "title": title,
                "link": link,
                "pub_date": pub_date,
                "description": description,
            }
        )

    if not items:
        raise RuntimeError("Không tìm thấy tin tức AI nào từ nguồn RSS.")

    return items


def build_homepage(news_items, updated_at, output_path="homepage.html"):
    escaped_items = []
    for item in news_items:
        escaped_items.append(
            {
                "title": html.escape(item["title"]),
                "link": html.escape(item["link"]),
                "pub_date": html.escape(item["pub_date"]),
                "description": html.escape(item["description"]),
            }
        )

    html_content = f"""<!DOCTYPE html>
<html lang="vi">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Tin tức AI mới nhất</title>
  <style>
    body {{ font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif; margin: 0; padding: 0; background: #f4f6fb; color: #111; }}
    .container {{ max-width: 900px; margin: 0 auto; padding: 24px; }}
    h1 {{ margin-bottom: 8px; }}
    .updated {{ color: #555; margin-bottom: 24px; }}
    .card {{ background: #fff; border: 1px solid #dde2ea; border-radius: 12px; padding: 18px; margin-bottom: 16px; box-shadow: 0 2px 8px rgba(20, 30, 60, 0.05); }}
    .card a {{ color: #1a73e8; text-decoration: none; font-size: 1.1rem; font-weight: 600; }}
    .card a:hover {{ text-decoration: underline; }}
    .meta {{ color: #666; font-size: 0.95rem; margin-top: 8px; }}
    .footer {{ margin-top: 36px; color: #777; font-size: 0.9rem; }}
  </style>
</head>
<body>
  <div class="container">
    <h1>5 tin tức AI mới nhất</h1>
    <p class="updated">Cập nhật: {html.escape(updated_at)}</p>
"""

    for item in escaped_items:
        html_content += f"""
    <article class='card'>
      <a href='{item['link']}' target='_blank' rel='noopener noreferrer'>{item['title']}</a>
      <div class='meta'>{item['pub_date']}</div>
      <p>{item['description']}</p>
    </article>
"""

    html_content += """
    <p class='footer'>Đây là trang chủ tổng hợp 5 tin AI mới nhất mỗi sáng theo giờ Việt Nam. Chạy lại script để cập nhật tin tức.</p>
  </div>
</body>
</html>
"""

    with open(output_path, "w", encoding="utf-8") as f:
        f.write(html_content)

    return output_path


def print_news(news_items, updated_at):
    print(f"Tin tức AI mới nhất - Cập nhật: {updated_at}")
    print("=" * 72)
    for index, item in enumerate(news_items, start=1):
        print(f"{index}. {item['title']}")
        print(f"   Link: {item['link']}")
        if item["pub_date"]:
            print(f"   Ngày: {item['pub_date']}")
        if item["description"]:
            print(f"   Miêu tả: {item['description']}")
        print()


def parse_args():
    parser = argparse.ArgumentParser(
        description="Thu thập tin tức AI mới nhất và tạo trang chủ hiển thị 5 tin mới nhất."
    )
    parser.add_argument(
        "--output",
        default="homepage.html",
        help="Đường dẫn file HTML đầu ra (mặc định: homepage.html).",
    )
    parser.add_argument(
        "--count",
        type=int,
        default=5,
        help="Số tin tức AI mới nhất cần hiển thị (mặc định: 5).",
    )
    parser.add_argument(
        "--no-html",
        action="store_true",
        help="Chỉ in báo cáo ra terminal, không tạo file HTML.",
    )
    return parser.parse_args()


def main():
    args = parse_args()
    try:
        news_items = fetch_ai_news(max_items=args.count)
    except Exception as exc:
        print(f"Lỗi: {exc}")
        sys.exit(1)

    updated_at = get_vn_now().strftime("%Y-%m-%d %H:%M:%S %Z")
    print_news(news_items, updated_at)

    if not args.no_html:
        homepage_path = build_homepage(news_items, updated_at, output_path=args.output)
        print(f"Trang chủ đã được tạo tại: {homepage_path}")


if __name__ == "__main__":
    main()

# VN Stock Evaluator

Một công cụ Python đơn giản để đánh giá cổ phiếu Việt Nam bằng cách nhập mã chứng khoán.

## Cách dùng

1. Mở terminal và chuyển đến thư mục `Study AI`.
2. Chạy lệnh:

```bash
python3 stock_evaluator.py VIC
```

3. Hoặc chỉ chạy `python3 stock_evaluator.py` rồi nhập mã cổ phiếu khi được nhắc.

## Tin tức AI mỗi sáng

- Dùng `ai_news_fetcher.py` để thu thập 5 tin tức AI mới nhất trên thế giới và tạo trang chủ HTML.
- Chạy lệnh:

```bash
python3 ai_news_fetcher.py
```

- File HTML đầu ra mặc định là `homepage.html`.
- Nếu muốn chỉ in ra terminal và không tạo file HTML, dùng:

```bash
python3 ai_news_fetcher.py --no-html
```

- Nếu muốn tạo file HTML với tên khác, dùng:

```bash
python3 ai_news_fetcher.py --output latest_ai_news.html
```

### Lên lịch chạy mỗi sáng giờ Việt Nam

Trên macOS / Linux, bạn có thể dùng `cron` để chạy vào giờ Việt Nam mỗi sáng. Ví dụ:

```bash
0 7 * * * cd /Users/hieupham/Documents/Study_AI/vn_stock_tool && /usr/bin/python3 ai_news_fetcher.py
```

Nếu muốn mở ngay trang chủ, mở `homepage.html` với trình duyệt.

## Giao diện web (không dùng terminal)

- Bây giờ bạn có thể chạy một giao diện web đơn giản để xem 5 tin AI mới nhất tại `http://127.0.0.1:5000`.
- Cài dependency và chạy:

```bash
cd /Users/hieupham/Documents/Study_AI/vn_stock_tool
python3 -m pip install -r requirements.txt
python3 web_app.py
```

- Mở trình duyệt tới `http://127.0.0.1:5000` để xem trang chủ và nhấn nút "Cập nhật" khi cần tải lại tin.

### Tự động khởi động mỗi sáng (07:00 giờ Việt Nam)

Bạn có thể tự động khởi động `web_app.py` mỗi sáng lúc 07:00 giờ Việt Nam bằng một trong các cách sau:

- Dùng `cron` (đa nền tảng): mở `crontab -e` và dán nội dung của `crontab_sample.txt`, hoặc cài trực tiếp:

```bash
crontab /Users/hieupham/Documents/Study_AI/vn_stock_tool/crontab_sample.txt
```

- Trên macOS bạn có thể dùng `launchd` bằng cách copy `com.vn.ai_news_web.plist` vào `~/Library/LaunchAgents/` rồi load:

```bash
cp /Users/hieupham/Documents/Study_AI/vn_stock_tool/com.vn.ai_news_web.plist ~/Library/LaunchAgents/
launchctl load ~/Library/LaunchAgents/com.vn.ai_news_web.plist
```

- Script wrapper `start_web_app.sh` khởi chạy app nền, ghi PID vào `web_app.pid` và ghi log vào `web_app.log`.



## Lưu ý

- Công cụ dùng API `https://cafef.vn/du-lieu/Ajax/PageNew/RealtimePricesHeader.ashx` để lấy dữ liệu.
- Đây là đánh giá sơ bộ, không phải khuyến nghị đầu tư.

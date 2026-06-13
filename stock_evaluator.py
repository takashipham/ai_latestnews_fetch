#!/usr/bin/env python3
import json
import sys
import urllib.error
import urllib.parse
import urllib.request

API_URL = "https://cafef.vn/du-lieu/Ajax/PageNew/RealtimePricesHeader.ashx?symbols="


def normalize_symbol(symbol: str) -> str:
    symbol = symbol.strip().upper()
    if not symbol:
        return symbol
    if "." in symbol:
        symbol = symbol.split(".")[0]
    return symbol


def format_number(value):
    try:
        return f"{int(value):,}"
    except (TypeError, ValueError):
        try:
            return f"{float(value):,}"
        except Exception:
            return str(value)


def safe_float(value, default=0.0):
    try:
        return float(value)
    except Exception:
        return default


def get_stock_data(symbol: str):
    if not symbol:
        raise ValueError("Cần nhập mã chứng khoán.")

    symbol = normalize_symbol(symbol)
    url = API_URL + urllib.parse.quote(symbol)
    req = urllib.request.Request(
        url,
        headers={
            "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)",
            "Accept": "application/json, text/javascript, */*; q=0.01",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="ignore")
    except urllib.error.HTTPError as exc:
        raise RuntimeError(f"Lỗi HTTP khi gọi API: {exc.code} {exc.reason}")
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Lỗi kết nối API: {exc.reason}")

    try:
        payload = json.loads(body)
    except json.JSONDecodeError:
        raise RuntimeError("Không thể phân tích dữ liệu trả về từ API.")

    if symbol not in payload:
        raise RuntimeError(f"Không tìm thấy dữ liệu cho mã {symbol}.")

    return payload[symbol]


def evaluate_stock(data: dict) -> str:
    price = safe_float(data.get("Price"))
    ref_price = safe_float(data.get("RefPrice"))
    open_price = safe_float(data.get("OpenPrice"))
    high_price = safe_float(data.get("HighPrice"))
    low_price = safe_float(data.get("LowPrice"))
    floor_price = safe_float(data.get("FloorPrice"))
    ceiling_price = safe_float(data.get("CeilingPrice"))
    volume = safe_float(data.get("Volume"))
    foreign_buy = safe_float(data.get("ForeignBuyVolume"))
    foreign_sell = safe_float(data.get("ForeignSellVolume"))
    foreign_net = safe_float(data.get("ForeignNetVolume"))

    if ref_price:
        change = price - ref_price
        change_pct = change / ref_price * 100
    else:
        change = 0.0
        change_pct = 0.0

    if open_price:
        delta_open_pct = (price - open_price) / open_price * 100
    else:
        delta_open_pct = 0.0

    if volume >= 5_000_000:
        liquidity = "rất cao"
    elif volume >= 1_000_000:
        liquidity = "vừa phải"
    elif volume > 0:
        liquidity = "thấp"
    else:
        liquidity = "không có giao dịch"

    if foreign_net > 0:
        foreign_flow = f"khối ngoại mua ròng ({format_number(foreign_net)})"
    elif foreign_net < 0:
        foreign_flow = f"khối ngoại bán ròng ({format_number(abs(foreign_net))})"
    else:
        foreign_flow = "khối ngoại trung tính"

    if change_pct > 1.0:
        trend = "tăng mạnh"
    elif change_pct > 0.2:
        trend = "tăng nhẹ"
    elif change_pct < -1.0:
        trend = "giảm mạnh"
    elif change_pct < -0.2:
        trend = "giảm nhẹ"
    else:
        trend = "giữ tham chiếu"

    notes = []
    if price and ceiling_price and abs(price - ceiling_price) / ceiling_price < 0.01:
        notes.append("Giá đang rất gần giá trần.")
    if price and floor_price and abs(price - floor_price) / floor_price < 0.01:
        notes.append("Giá đang rất gần giá sàn.")
    if price and open_price and abs(price - open_price) / open_price > 0.03:
        notes.append("Biến động trong ngày trên 3% so với giá mở cửa.")
    if foreign_net < 0 and abs(foreign_net) > 200_000:
        notes.append("Khối ngoại đang bán ròng khá lớn.")
    if foreign_net > 200_000:
        notes.append("Khối ngoại đang mua ròng đáng chú ý.")

    summary_lines = [
        f"Mã: {data.get('Symbol', '').strip() or data.get('Symbol')}",
        f"Giá hiện tại: {price:,} VND ({change:+.2f} VND, {change_pct:+.2f}% so với tham chiếu)",
        f"Tham chiếu: {ref_price:,} | Mở cửa: {open_price:,} | Cao nhất: {high_price:,} | Thấp nhất: {low_price:,}",
        f"Giá trần: {ceiling_price:,} | Giá sàn: {floor_price:,}",
        f"Khối lượng: {format_number(volume)} | Thanh khoản: {liquidity}",
        f"{foreign_flow}. Mua: {format_number(foreign_buy)} | Bán: {format_number(foreign_sell)}",
        f"Xu hướng dữ liệu: {trend}. Sự thay đổi so với giá mở cửa: {delta_open_pct:+.2f}%.",
    ]

    if notes:
        summary_lines.append("Ghi chú: " + " ".join(notes))
    summary_lines.append("Lưu ý: Đây không phải là khuyến nghị đầu tư. Hãy tham khảo thêm báo cáo và tin tức trước khi quyết định.")
    return "\n".join(summary_lines)


def main():
    if len(sys.argv) > 1:
        symbol = sys.argv[1]
    else:
        symbol = input("Nhập mã chứng khoán Việt Nam (ví dụ: VIC): ").strip()

    if not symbol:
        print("Vui lòng nhập mã chứng khoán.")
        sys.exit(1)

    try:
        data = get_stock_data(symbol)
        print(evaluate_stock(data))
    except Exception as exc:
        print(f"Lỗi: {exc}")
        sys.exit(1)


if __name__ == "__main__":
    main()

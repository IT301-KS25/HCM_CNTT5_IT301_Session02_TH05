"""Nghiệp vụ nhật ký quẹt thẻ ra vào tòa nhà văn phòng Viettel Tower.

Mỗi lượt quẹt là một list: [mã thẻ, giờ quẹt tính bằng phút từ 00:00]. Nhật ký xếp theo thời gian, cũ trước mới sau.
"""
import timeit

SAMPLE_LOGS = [
    ["VT1024", 470], ["VT2048", 475], ["VT1024", 485], ["VT3001", 490],
    ["VT2048", 520], ["VT1024", 720], ["VT3001", 725], ["VT4096", 810],
]


def make_logs():
    """Có sẵn. Trả về bản sao nhật ký mẫu."""
    return [log[:] for log in SAMPLE_LOGS]


def make_big_logs(n):
    """Có sẵn. Nhật ký giả lập n lượt (xếp theo thời gian) dùng để đo hiệu năng."""
    return [[f"VT{1000 + k % 500}", k * 1440 // n] for k in range(n)]


def to_text(minute):
    """Có sẵn. 485 -> "08:05"."""
    return f"{minute // 60:02d}:{minute % 60:02d}"


def parse_time(text):
    """Đổi "HH:MM" thành số phút từ 00:00. Sai dạng hoặc ngoài 00:00-23:59 báo
    ValueError("Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59")."""
    error_message = "Giờ quẹt phải có dạng HH:MM từ 00:00 đến 23:59"
    text = text.strip()  # bỏ khoảng trắng hai đầu

    # đúng dạng HH:MM: dài 5 ký tự, ký tự thứ 3 là dấu ':', còn lại là chữ số
    if len(text) != 5 or text[2] != ":":
        raise ValueError(error_message)
    if not (text[:2].isdigit() and text[3:].isdigit()):
        raise ValueError(error_message)

    hour = int(text[:2])
    minute = int(text[3:])
    if hour > 23 or minute > 59:
        raise ValueError(error_message)
    return hour * 60 + minute


def latest(logs, k):
    """List k lượt gần nhất, mới nhất trước (ít hơn k thì trả tất cả); không làm đổi logs."""
    if k <= 0:
        return []
    # logs[-k:] lấy k lượt cuối (tạo list mới), [::-1] đảo để mới nhất đứng trước
    return logs[-k:][::-1]


def add_swipe(logs, card, time_text):
    """Ghi lượt quẹt vào cuối nhật ký, trả về lượt mới. Lỗi (nhật ký giữ nguyên):
    "Mã thẻ phải gồm VT và 4 chữ số", thông báo của parse_time,
    "Giờ quẹt không được sớm hơn lượt trước (<HH:MM>)"."""
    card = card.strip().upper()  # chuẩn hóa mã thẻ về chữ hoa

    # mã thẻ hợp lệ: VT + đúng 4 chữ số
    if len(card) != 6 or not card.startswith("VT") or not card[2:].isdigit():
        raise ValueError("Mã thẻ phải gồm VT và 4 chữ số")

    minute = parse_time(time_text)  # giờ sai thì parse_time tự báo lỗi

    # nhật ký xếp theo thời gian nên chỉ cần so với lượt cuối
    if logs and minute < logs[-1][1]:
        raise ValueError(f"Giờ quẹt không được sớm hơn lượt trước ({to_text(logs[-1][1])})")

    # qua hết kiểm tra mới ghi, nên lỗi thì nhật ký không bị đổi
    swipe = [card, minute]
    logs.append(swipe)
    return swipe


def count_card(logs, card):
    """Số lượt quẹt của một thẻ (không phân biệt hoa thường)."""
    card = card.strip().upper()
    count = 0
    for log in logs:
        if log[0] == card:
            count += 1
    return count


def busiest_hour(logs):
    """(giờ đông nhất 0-23, số lượt trong giờ đó); bằng nhau lấy giờ sớm hơn; nhật ký rỗng trả (None, 0).
    Dùng một list 24 bộ đếm: bộ nhớ phụ không tăng theo số lượt."""
    counters = [0] * 24  # counters[h] = số lượt trong giờ h
    for log in logs:
        counters[log[1] // 60] += 1

    best = max(counters)
    if best == 0:
        return (None, 0)
    # index trả về vị trí đầu tiên có giá trị best, tức là giờ sớm nhất
    return (counters.index(best), best)


def benchmark(sizes, number=10):
    """Đo bằng timeit trên make_big_logs(n) với từng n trong sizes. Trả về list bộ
    (n, ms một lần count_card(logs, "VT1000"), ms một lần busiest_hour(logs))."""
    rows = []
    for n in sizes:
        logs = make_big_logs(n)  # tạo dữ liệu ngoài phần đo để không tính vào thời gian
        total_count = timeit.timeit(lambda: count_card(logs, "VT1000"), number=number)
        total_busiest = timeit.timeit(lambda: busiest_hour(logs), number=number)
        # timeit trả tổng giây của `number` lần: chia number rồi nhân 1000 ra ms một lần
        rows.append((n, total_count / number * 1000, total_busiest / number * 1000))
    return rows
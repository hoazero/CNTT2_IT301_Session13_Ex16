
"""Điểm đánh giá trung bình của tài xế Xanh SM và cảnh báo tài xế cần nhắc nhở."""


def normalize(code):
    """Có sẵn. Mã tài xế chuẩn: bỏ khoảng trắng hai đầu, chữ in hoa."""
    return code.strip().upper()


def is_valid_stars(stars):
    """Có sẵn. Số sao hợp lệ: số nguyên từ 1 đến 5."""
    return isinstance(stars, int) and 1 <= stars <= 5


def averages_v1(ratings, drivers):
    """
    Giải pháp 1: Duyệt toàn bộ danh sách đánh giá cho từng tài xế.

    Trả về dict:
    Mã tài xế -> (điểm trung bình làm tròn 2 chữ số, số đánh giá hợp lệ).
    Nếu chưa có đánh giá hợp lệ thì trả về (None, 0).
    """
    result = {}

    for driver in drivers:
        code = normalize(driver)
        total = 0
        count = 0

        for rated_driver, stars in ratings:
            if normalize(rated_driver) == code and is_valid_stars(stars):
                total += stars
                count += 1

        if count > 0:
            result[code] = (round(total / count, 2), count)
        else:
            result[code] = (None, 0)

    return result


def averages_v2(ratings, drivers):
    """
    Giải pháp 2: Dùng dict để tổng hợp điểm trong một lượt duyệt ratings.

    Trả về kết quả giống averages_v1 nhưng có hiệu suất tốt hơn
    khi số lượng đánh giá và tài xế lớn.
    """
    totals = {}

    # Khởi tạo tổng điểm và số lượt đánh giá cho từng tài xế
    for driver in drivers:
        code = normalize(driver)
        totals[code] = [0, 0]

    # Duyệt danh sách đánh giá một lần
    for rated_driver, stars in ratings:
        if not is_valid_stars(stars):
            continue

        code = normalize(rated_driver)

        # Chỉ tính những tài xế nằm trong danh sách cần thống kê
        if code in totals:
            totals[code][0] += stars
            totals[code][1] += 1

    # Tính điểm trung bình và tạo kết quả
    result = {}

    for driver in drivers:
        code = normalize(driver)
        total, count = totals[code]

        if count > 0:
            result[code] = (round(total / count, 2), count)
        else:
            result[code] = (None, 0)

    return result


def warning_lines(ratings, drivers, threshold):
    """
    Trả về danh sách dòng cảnh báo.

    Điều kiện cảnh báo:
    - Có ít nhất 3 đánh giá hợp lệ.
    - Điểm trung bình thấp hơn threshold.
    """
    averages = averages_v2(ratings, drivers)
    warnings = []

    for driver in drivers:
        code = normalize(driver)
        average, count = averages[code]

        if count >= 3 and average < threshold:
            warnings.append(
                f"{code}: {average:.2f} sao ({count} đánh giá) - cần nhắc nhở"
            )

    if not warnings:
        return ["Không có tài xế cần nhắc nhở"]

    return warnings


if __name__ == "__main__":
    ratings = [
        ("TX1001", 5),
        ("TX1002", 3),
        ("tx1001 ", 4),
        ("TX1003", 4),
        ("TX1002", 4),
        ("TX1002", 3),
        ("TX1003", 6),
        ("TX1003", 3),
        ("TX1002", 0),
        ("TX1009", 5),
        ("TX1003", 4),
        ("TX1001", 5)
    ]

    drivers = ["TX1001", "TX1002", "TX1003", "TX1004"]

    print(averages_v2(ratings, drivers))

    for line in warning_lines(ratings, drivers, 3.8):
        print(line)

    print(averages_v1(ratings, drivers) == averages_v2(ratings, drivers))

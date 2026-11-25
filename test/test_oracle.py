
import csv
import os


def load_oracle_results(oracle_filename="test_oracle.csv",
                        test_case=None,
                        algorithm=None):
    """
    Đọc dữ liệu chuẩn từ Test Oracle.
    Lọc theo TestCase và Algorithm.
    """
    oracle_data = {}

    if not os.path.exists(oracle_filename):
        print(f"[FAIL] Không tìm thấy file Oracle: {oracle_filename}")
        return oracle_data

    with open(oracle_filename, mode="r", encoding="utf-8-sig",
              newline="") as file:

        reader = csv.DictReader(file)

        for row in reader:
            # Lọc theo TestCase
            if test_case is not None:
                if row["TestCase"].strip() != str(test_case).strip():
                    continue

            # Lọc theo Algorithm
            if algorithm is not None:
                if row["Algorithm"].strip().upper() != str(algorithm).strip().upper():
                    continue

            pid = row["PID"].strip()

            arrival_time = int(row["ArrivalTime"])
            start_time = int(row["StartTime"])

            oracle_data[pid] = {
                "waiting_time": int(row["WaitingTime"]),
                "turnaround_time": int(row["TurnaroundTime"]),
                "response_time": start_time - arrival_time
            }

    return oracle_data


def verify_results(actual_results, oracle_filename="test_oracle.csv",
                   test_case=None, algorithm=None):
    """
    So sánh kết quả thực tế với kết quả chuẩn từ Test Oracle.

    actual_results là danh sách các đối tượng Process.
    """

    oracle_data = load_oracle_results(
        oracle_filename,
        test_case,
        algorithm
    )

    if not oracle_data:
        print("[FAIL] Không tìm thấy dữ liệu Oracle phù hợp.")
        return False

    mismatch_count = 0

    # Chuyển kết quả thực tế từ list Process thành dictionary
    actual_data = {}

    for process in actual_results:
        actual_data[str(process.pid)] = {
            "waiting_time": process.waiting_time,
            "turnaround_time": process.turnaround_time,
            "response_time": process.response_time
        }

    print("Đang đối chiếu kết quả với Test Oracle...")

    # Kiểm tra kết quả thực tế
    for pid, actual in actual_data.items():

        if pid not in oracle_data:
            print(f"[LỖI] PID {pid} không tồn tại trong Oracle.")
            mismatch_count += 1
            continue

        expected = oracle_data[pid]

        # So sánh WT, TAT và RT
        for metric in [
            "waiting_time",
            "turnaround_time",
            "response_time"
        ]:
            actual_value = actual[metric]
            expected_value = expected[metric]

            if actual_value != expected_value:
                print(
                    f"[SAI] PID {pid} - {metric}: "
                    f"Thực tế = {actual_value}, "
                    f"Oracle = {expected_value}"
                )
                mismatch_count += 1

    # Kiểm tra các PID có trong Oracle nhưng thiếu ở kết quả thực tế
    for pid in oracle_data:
        if pid not in actual_data:
            print(f"[LỖI] PID {pid} có trong Oracle nhưng không có kết quả thực tế.")
            mismatch_count += 1

    # Tổng kết
    if mismatch_count == 0:
        print("[PASS] Kết quả khớp với Test Oracle!")
        return True

    print(f"[FAIL] Có {mismatch_count} sai lệch!")
    return False


if __name__ == "__main__":
    print("Đang kiểm tra module Test Oracle...")

    data = load_oracle_results()

    print(f"Đã tải {len(data)} bản ghi chuẩn từ Oracle.")

"""Chạy FCFS/SJF trên các bộ dữ liệu và tự động đối chiếu với Test Oracle."""

from pathlib import Path
import sys
import pandas as pd

from src.cpu_scheduler import (
    Process,
    sjf_non_preemptive,
    fcfs,
    calculate_performance_metrics,
)
from test_oracle import verify_results


BASE_DIR = Path(__file__).resolve().parent
ORACLE_FILE = BASE_DIR / "test_oracle.csv"


def run_tests():
    if not ORACLE_FILE.exists():
        print(f"[FAIL] Không tìm thấy dữ liệu kiểm thử: {ORACLE_FILE}")
        return False

    df = pd.read_csv(ORACLE_FILE)
    required = {
        "TestCase", "Algorithm", "PID", "ArrivalTime", "BurstTime",
        "StartTime", "CompletionTime", "TurnaroundTime", "WaitingTime",
    }
    missing = required - set(df.columns)
    if missing:
        print(f"[FAIL] CSV thiếu cột: {', '.join(sorted(missing))}")
        return False

    print(f"=== Đã tải Test Oracle: {len(df)} dòng dữ liệu ===")
    all_passed = True

    for (test_case, algo), group in df.groupby(["TestCase", "Algorithm"], sort=True):
        algo = str(algo).upper()
        processes = [
            Process(row.PID, row.ArrivalTime, row.BurstTime)
            for row in group.itertuples(index=False)
        ]

        if algo == "FCFS":
            results = fcfs(processes)
        elif algo == "SJF":
            results = sjf_non_preemptive(processes)
        else:
            print(f"[FAIL] Thuật toán không được hỗ trợ: {algo}")
            all_passed = False
            continue

        print(f"\n--- {test_case} [{algo}] ---")
        for process in results:
            print(
                f"PID: {process.pid} | Start: {process.start_time} | "
                f"Completion: {process.completion_time} | "
                f"TAT: {process.turnaround_time} | WT: {process.waiting_time} | "
                f"RT: {process.response_time}"
            )

        metrics = calculate_performance_metrics(results)
        print(
            "-> Trung bình: "
            f"WT={metrics['Average_Waiting_Time']}, "
            f"TAT={metrics['Average_Turnaround_Time']}, "
            f"RT={metrics['Average_Response_Time']}"
        )

        passed = verify_results(
            results,
            oracle_filename=ORACLE_FILE,
            test_case=test_case,
            algorithm=algo,
        )
        all_passed = all_passed and passed

    print("\n========== KẾT QUẢ TỔNG ==========")
    if all_passed:
        print("[PASS] TẤT CẢ BỘ KIỂM THỬ ĐỀU ĐẠT.")
    else:
        print("[FAIL] CÓ BỘ KIỂM THỬ KHÔNG ĐẠT. Vui lòng kiểm tra các lỗi phía trên.")
    return all_passed


if __name__ == "__main__":
    sys.exit(0 if run_tests() else 1)

"""
Windows Auto Shutdown Timer
알람 시간에 윈도우를 자동 종료하는 프로그램
"""

import tkinter as tk
from tkinter import ttk
from datetime import datetime, timedelta
import subprocess
import threading
import time
import sys
import os


class ShutdownTimer:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Windows 자동 종료")
        self.root.resizable(False, False)

        # 창 크기 설정 (작게)
        window_width = 280
        window_height = 200

        # 화면 중앙에 배치
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        x = (screen_width - window_width) // 2
        y = (screen_height - window_height) // 2
        self.root.geometry(f"{window_width}x{window_height}+{x}+{y}")

        # 항상 위에 표시
        self.root.attributes('-topmost', True)

        self.timer_running = False
        self.shutdown_thread = None
        self.target_time = None

        self.setup_ui()

    def setup_ui(self):
        # 메인 프레임
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # 제목
        title_label = ttk.Label(main_frame, text="종료 시간 설정", font=("맑은 고딕", 11, "bold"))
        title_label.pack(pady=(0, 15))

        # 시간 선택 프레임
        time_frame = ttk.Frame(main_frame)
        time_frame.pack(pady=5)

        # 기본값: 현재 시간 + 10분
        default_time = datetime.now() + timedelta(minutes=10)

        # 시간 콤보박스
        self.hour_var = tk.StringVar(value=f"{default_time.hour:02d}")
        self.hour_combo = ttk.Combobox(time_frame, textvariable=self.hour_var,
                                        values=[f"{i:02d}" for i in range(24)],
                                        width=5, state="readonly")
        self.hour_combo.pack(side=tk.LEFT, padx=2)

        ttk.Label(time_frame, text="시", font=("맑은 고딕", 10)).pack(side=tk.LEFT, padx=(0, 10))

        # 분 콤보박스
        self.minute_var = tk.StringVar(value=f"{default_time.minute:02d}")
        self.minute_combo = ttk.Combobox(time_frame, textvariable=self.minute_var,
                                          values=[f"{i:02d}" for i in range(60)],
                                          width=5, state="readonly")
        self.minute_combo.pack(side=tk.LEFT, padx=2)

        ttk.Label(time_frame, text="분", font=("맑은 고딕", 10)).pack(side=tk.LEFT)

        # 상태 표시
        self.status_var = tk.StringVar(value="대기 중")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var,
                                       font=("맑은 고딕", 9), foreground="gray")
        self.status_label.pack(pady=15)

        # 버튼 프레임
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=5)

        # 시작 버튼
        self.start_btn = ttk.Button(btn_frame, text="시작", command=self.start_timer, width=10)
        self.start_btn.pack(side=tk.LEFT, padx=5)

        # 취소 버튼
        self.cancel_btn = ttk.Button(btn_frame, text="취소", command=self.cancel_timer,
                                      width=10, state=tk.DISABLED)
        self.cancel_btn.pack(side=tk.LEFT, padx=5)

    def start_timer(self):
        try:
            hour = int(self.hour_var.get())
            minute = int(self.minute_var.get())

            # 목표 시간 계산
            now = datetime.now()
            self.target_time = now.replace(hour=hour, minute=minute, second=0, microsecond=0)

            # 이미 지난 시간이면 다음 날로 설정
            if self.target_time <= now:
                self.target_time += timedelta(days=1)

            # 타이머 시작
            self.timer_running = True
            self.start_btn.config(state=tk.DISABLED)
            self.cancel_btn.config(state=tk.NORMAL)
            self.hour_combo.config(state=tk.DISABLED)
            self.minute_combo.config(state=tk.DISABLED)

            # 카운트다운 스레드 시작
            self.shutdown_thread = threading.Thread(target=self.countdown, daemon=True)
            self.shutdown_thread.start()

        except ValueError:
            self.status_var.set("시간 선택 오류")

    def countdown(self):
        while self.timer_running:
            now = datetime.now()
            remaining = self.target_time - now

            if remaining.total_seconds() <= 0:
                self.execute_shutdown()
                break

            # 남은 시간 표시
            hours, remainder = divmod(int(remaining.total_seconds()), 3600)
            minutes, seconds = divmod(remainder, 60)

            status_text = f"종료까지: {hours:02d}:{minutes:02d}:{seconds:02d}"
            self.root.after(0, lambda t=status_text: self.status_var.set(t))

            time.sleep(1)

    def execute_shutdown(self):
        # 윈도우 즉시 종료 (팝업 없음)
        subprocess.run(["shutdown", "/s", "/t", "0"], shell=True)

    def cancel_timer(self):
        self.timer_running = False

        # 예약된 종료 취소
        try:
            subprocess.run(["shutdown", "/a"], shell=True, stderr=subprocess.DEVNULL)
        except:
            pass

        self.reset_ui()
        self.status_var.set("취소됨")

    def reset_ui(self):
        self.timer_running = False
        self.start_btn.config(state=tk.NORMAL)
        self.cancel_btn.config(state=tk.DISABLED)
        self.hour_combo.config(state="readonly")
        self.minute_combo.config(state="readonly")

    def run(self):
        # 창 닫기 이벤트 처리
        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    def on_close(self):
        # 팝업 없이 바로 종료
        self.timer_running = False
        self.root.destroy()


if __name__ == "__main__":
    app = ShutdownTimer()
    app.run()

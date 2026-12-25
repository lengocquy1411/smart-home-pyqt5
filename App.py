import sys
from datetime import datetime
from PyQt5 import uic
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtWidgets import QApplication, QMainWindow


class App(QMainWindow):
    LAMP_MODES = [
        ("Tắt", "Nhấn để bật Sáng trắng", "#334155"),
        ("Sáng trắng", "Nhấn để chuyển Sáng vàng", "#0284C7"),
        ("Sáng vàng", "Nhấn để chuyển Đèn ngủ", "#D97706"),
        ("Đèn ngủ (mờ)", "Nhấn để Tắt đèn", "#EA580C"),
    ]

    def __init__(self):
        super().__init__()
        uic.loadUi("dieu_khien_xin.ui", self)

        # Trạng thái ban đầu
        self.lamp_mode = 2  # 0: Tắt, 1: Trắng, 2: Vàng, 3: Ngủ
        self.fan_on = True
        self.fan_speed = 2
        self.fan_mist = True
        self.fan_swing = False
        self.ac_on = True
        self.ac_mode = "cool"  # "cool" hoặc "heat"
        self.ac_temp = 24

        # Gom nhóm các widget đã có sẵn trong file .ui
        self.lamp_chips = [self.chip_off, self.chip_white, self.chip_yellow, self.chip_night]
        self.speed_btns = [self.speed_btn_1, self.speed_btn_2, self.speed_btn_3]

        # Kết nối sự kiện nút bấm
        self.all_on_btn.clicked.connect(self.turn_all_on)
        self.all_off_btn.clicked.connect(self.turn_all_off)

        # Đèn
        self.lamp_cycle_btn.clicked.connect(self.cycle_lamp_mode)

        # Quạt
        self.speed_btn_1.clicked.connect(lambda: self.set_fan_speed(1))
        self.speed_btn_2.clicked.connect(lambda: self.set_fan_speed(2))
        self.speed_btn_3.clicked.connect(lambda: self.set_fan_speed(3))
        self.mist_btn.clicked.connect(self.toggle_fan_mist)
        self.swing_btn.clicked.connect(self.toggle_fan_swing)
        self.fan_off_btn.clicked.connect(lambda: self.set_fan(False))
        self.fan_on_btn.clicked.connect(lambda: self.set_fan(True))

        # Máy lạnh
        self.cool_btn.clicked.connect(lambda: self.set_ac_mode("cool"))
        self.heat_btn.clicked.connect(lambda: self.set_ac_mode("heat"))
        self.minus_btn.clicked.connect(lambda: self.change_temp(-1))
        self.plus_btn.clicked.connect(lambda: self.change_temp(1))
        self.ac_off_btn.clicked.connect(lambda: self.set_ac(False))
        self.ac_on_btn.clicked.connect(lambda: self.set_ac(True))

        # Ngữ cảnh nhanh & Nhật ký
        self.b_guest.clicked.connect(self.scene_guest)
        self.b_nap.clicked.connect(self.scene_nap)
        self.b_sleep.clicked.connect(self.scene_sleep)
        self.b_away.clicked.connect(self.turn_all_off)
        self.clear_btn.clicked.connect(self.log_list.clear)

        # Đổi con trỏ chuột thành bàn tay cho dễ nhìn
        for btn in (
            self.lamp_cycle_btn, self.mist_btn, self.swing_btn,
            self.cool_btn, self.heat_btn, self.clear_btn,
            self.all_on_btn, self.all_off_btn, *self.speed_btns,
            self.fan_on_btn, self.fan_off_btn, self.ac_on_btn, self.ac_off_btn,
            self.minus_btn, self.plus_btn,
            self.b_guest, self.b_nap, self.b_sleep, self.b_away,
        ):
            btn.setCursor(Qt.PointingHandCursor)

        # Đồng hồ chạy real-time
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)
        self.update_clock()

        self.sync_ui()
        self.add_log("Hệ thống sẵn sàng – Đã kết nối 3 thiết bị.")

    # ---------- Hàm tiện ích ----------
    def update_clock(self):
        self.clock_label.setText(datetime.now().strftime("%d/%m/%Y  •  %H:%M:%S"))

    def add_log(self, message):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_list.insertItem(0, f"[{ts}]  {message}")
        if self.log_list.count() > 25:
            self.log_list.takeItem(self.log_list.count() - 1)

    def style_badge(self, label, is_on, text_on="Đang bật", text_off="Đang tắt", custom_style=None):
        if custom_style:
            label.setText(text_on if is_on else text_off)
            label.setStyleSheet(custom_style)
            return
        if is_on:
            label.setText(f"● {text_on}")
            label.setStyleSheet(
                "background:#DCFCE7; color:#15803D; font-weight:bold; "
                "font-size:11px; padding:5px 12px; border-radius:11px;"
            )
        else:
            label.setText(f"● {text_off}")
            label.setStyleSheet(
                "background:#F1F5F9; color:#64748B; font-weight:bold; "
                "font-size:11px; padding:5px 12px; border-radius:11px;"
            )

    def style_toggle_pair(self, off_btn, on_btn, is_on, active_color):
        if is_on:
            on_btn.setStyleSheet(
                f"border-radius:10px; font-size:13px; font-weight:bold; "
                f"border:none; background-color:{active_color}; color:#FFFFFF;"
            )
            off_btn.setStyleSheet(
                "border-radius:10px; font-size:13px; font-weight:bold; "
                "border:1px solid #E2E8F0; background-color:#F8FAFC; color:#64748B;"
            )
        else:
            off_btn.setStyleSheet(
                "border-radius:10px; font-size:13px; font-weight:bold; "
                "border:none; background-color:#334155; color:#FFFFFF;"
            )
            on_btn.setStyleSheet(
                "border-radius:10px; font-size:13px; font-weight:bold; "
                "border:1px solid #E2E8F0; background-color:#F8FAFC; color:#64748B;"
            )

    # ---------- Xử lý sự kiện ----------
    def cycle_lamp_mode(self):
        self.lamp_mode = (self.lamp_mode + 1) % 4
        mode_name = self.LAMP_MODES[self.lamp_mode][0]
        self.add_log(f"Đèn chuyển sang chế độ: {mode_name}")
        self.sync_ui()

    def set_fan(self, on):
        self.fan_on = on
        self.add_log("Quạt: Đã bật" if on else "Quạt: Đã tắt")
        self.sync_ui()

    def set_fan_speed(self, level):
        self.fan_speed = level
        self.fan_on = True
        self.add_log(f"Quạt: Chỉnh tốc độ Mức {level}")
        self.sync_ui()

    def toggle_fan_mist(self):
        self.fan_mist = not self.fan_mist
        if self.fan_mist:
            self.fan_on = True
        self.add_log(f"Quạt phun sương: {'BẬT' if self.fan_mist else 'TẮT'}")
        self.sync_ui()

    def toggle_fan_swing(self):
        self.fan_swing = not self.fan_swing
        if self.fan_swing:
            self.fan_on = True
        self.add_log(f"Quạt đảo gió: {'BẬT' if self.fan_swing else 'TẮT'}")
        self.sync_ui()

    def set_ac(self, on):
        self.ac_on = on
        self.add_log("Máy lạnh: Đã bật" if on else "Máy lạnh: Đã tắt")
        self.sync_ui()

    def set_ac_mode(self, mode):
        self.ac_mode = mode
        self.ac_on = True
        if mode == "heat" and self.ac_temp < 24:
            self.ac_temp = 26
        elif mode == "cool" and self.ac_temp > 26:
            self.ac_temp = 24
        self.add_log(f"Máy lạnh: Chuyển sang chế độ {'Sưởi ấm' if mode == 'heat' else 'Làm lạnh'}")
        self.sync_ui()

    def change_temp(self, delta):
        self.ac_temp = max(16, min(30, self.ac_temp + delta))
        self.ac_on = True
        self.add_log(f"Máy lạnh: Đặt nhiệt độ {self.ac_temp}°C")
        self.sync_ui()

    def turn_all_on(self):
        self.lamp_mode = 1
        self.fan_on = True
        self.fan_speed = 2
        self.ac_on = True
        self.add_log("Đã bật tất cả 3 thiết bị.")
        self.sync_ui()

    def turn_all_off(self):
        self.lamp_mode = 0
        self.fan_on = False
        self.ac_on = False
        self.add_log("Đã tắt toàn bộ 3 thiết bị.")
        self.sync_ui()

    def scene_guest(self):
        self.lamp_mode = 1
        self.fan_on, self.fan_speed, self.fan_mist, self.fan_swing = True, 2, False, True
        self.ac_on, self.ac_mode, self.ac_temp = True, "cool", 24
        self.add_log("Kích hoạt ngữ cảnh: Tiếp khách")
        self.sync_ui()

    def scene_nap(self):
        self.lamp_mode = 0
        self.fan_on, self.fan_speed, self.fan_mist, self.fan_swing = True, 1, True, False
        self.ac_on, self.ac_mode, self.ac_temp = True, "cool", 26
        self.add_log("Kích hoạt ngữ cảnh: Nghỉ trưa")
        self.sync_ui()

    def scene_sleep(self):
        self.lamp_mode = 3
        self.fan_on, self.fan_mist, self.fan_swing = False, False, False
        self.ac_on, self.ac_mode, self.ac_temp = True, "heat", 25
        self.add_log("Kích hoạt ngữ cảnh: Ban đêm")
        self.sync_ui()

    # ---------- Đồng bộ giao diện ----------
    def sync_ui(self):
        # Đèn
        self.lamp_widget.set_mode(self.lamp_mode)
        mode_name, next_hint, btn_color = self.LAMP_MODES[self.lamp_mode]
        self.lamp_val.setText(mode_name)
        self.style_badge(self.lamp_badge, self.lamp_mode != 0, text_on=mode_name, text_off="Đang tắt")
        self.lamp_cycle_btn.setText(f"{next_hint}  ↻")
        self.lamp_cycle_btn.setStyleSheet(
            f"border-radius:11px; font-size:13px; font-weight:bold; "
            f"border:none; background-color:{btn_color}; color:#FFFFFF;"
        )
        chip_colors = ["#334155", "#0284C7", "#D97706", "#EA580C"]
        for i, chip in enumerate(self.lamp_chips):
            if i == self.lamp_mode:
                chip.setStyleSheet(
                    f"background:{chip_colors[i]}; color:#FFFFFF; font-size:11px; "
                    f"font-weight:bold; border-radius:8px;"
                )
            else:
                chip.setStyleSheet(
                    "background:#F1F5F9; color:#64748B; font-size:11px; "
                    "font-weight:600; border-radius:8px;"
                )

        # Quạt
        speed_names = {1: "Nhẹ", 2: "Vừa", 3: "Mạnh"}
        self.fan_widget.set_state(self.fan_on, self.fan_speed, self.fan_mist, self.fan_swing)
        self.fan_val.setText(speed_names[self.fan_speed] if self.fan_on else "Tắt")
        self.style_badge(self.fan_badge, self.fan_on, text_on="Đang bật", text_off="Đang tắt")
        self.style_toggle_pair(self.fan_off_btn, self.fan_on_btn, self.fan_on, "#0284C7")
        for idx, b in enumerate(self.speed_btns, start=1):
            if self.fan_on and idx == self.fan_speed:
                b.setStyleSheet(
                    "border-radius:8px; font-size:12px; font-weight:bold; "
                    "border:none; background-color:#0EA5E9; color:#FFFFFF;"
                )
            else:
                b.setStyleSheet(
                    "border-radius:8px; font-size:12px; font-weight:bold; "
                    "border:1px solid #CBD5E1; background-color:#FFFFFF; color:#334155;"
                )

        self.mist_btn.setStyleSheet(
            "border-radius:8px; font-size:12px; font-weight:bold; border:none; background:#06B6D4; color:#FFFFFF;"
            if (self.fan_on and self.fan_mist)
            else "border-radius:8px; font-size:12px; font-weight:bold; border:1px solid #CBD5E1; background:#F8FAFC; color:#475569;"
        )
        self.swing_btn.setStyleSheet(
            "border-radius:8px; font-size:12px; font-weight:bold; border:none; background:#0284C7; color:#FFFFFF;"
            if (self.fan_on and self.fan_swing)
            else "border-radius:8px; font-size:12px; font-weight:bold; border:1px solid #CBD5E1; background:#F8FAFC; color:#475569;"
        )

        # Máy lạnh
        self.ac_widget.set_state(self.ac_on, self.ac_mode, self.ac_temp)
        self.ac_temp_label.setText(f"{self.ac_temp} °C")
        is_heat = self.ac_mode == "heat"
        ac_active_color = "#F97316" if is_heat else "#0284C7"
        self.style_badge(
            self.ac_badge,
            self.ac_on,
            text_on="● Sưởi ấm" if is_heat else "● Làm lạnh",
            text_off="● Đang tắt",
            custom_style=(
                "background:#FFEDD5; color:#C2410C; font-weight:bold; font-size:11px; padding:5px 12px; border-radius:11px;"
                if (self.ac_on and is_heat)
                else (
                    "background:#E0F2FE; color:#0369A1; font-weight:bold; font-size:11px; padding:5px 12px; border-radius:11px;"
                    if self.ac_on
                    else "background:#F1F5F9; color:#64748B; font-weight:bold; font-size:11px; padding:5px 12px; border-radius:11px;"
                )
            ),
        )
        self.cool_btn.setStyleSheet(
            "border-radius:8px; font-size:12px; font-weight:bold; border:none; background:#0EA5E9; color:#FFFFFF;"
            if (self.ac_on and not is_heat)
            else "border-radius:8px; font-size:12px; font-weight:bold; border:1px solid #CBD5E1; background:#F8FAFC; color:#475569;"
        )
        self.heat_btn.setStyleSheet(
            "border-radius:8px; font-size:12px; font-weight:bold; border:none; background:#F97316; color:#FFFFFF;"
            if (self.ac_on and is_heat)
            else "border-radius:8px; font-size:12px; font-weight:bold; border:1px solid #CBD5E1; background:#F8FAFC; color:#475569;"
        )
        self.style_toggle_pair(self.ac_off_btn, self.ac_on_btn, self.ac_on, ac_active_color)

        active_count = sum([self.lamp_mode != 0, self.fan_on, self.ac_on])
        self.summary_badge.setText(f"Đang bật: {active_count} / 3 thiết bị")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = App()
    win.showMaximized()
    sys.exit(app.exec_())

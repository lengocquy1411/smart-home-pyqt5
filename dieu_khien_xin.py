import math
import random
import sys
from datetime import datetime
from PyQt5.QtCore import QPointF, QRectF, Qt, QTimer
from PyQt5.QtGui import (
    QBrush,
    QColor,
    QFont,
    QLinearGradient,
    QPainter,
    QPen,
    QRadialGradient,
)
from PyQt5.QtWidgets import (
    QApplication,
    QFrame,
    QGraphicsDropShadowEffect,
    QHBoxLayout,
    QLabel,
    QListWidget,
    QMainWindow,
    QPushButton,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)


# ======================= 1. ĐÈN THÔNG MINH (4 CHẾ ĐỘ) =======================
class LampWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 195)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.mode = 0  # 0: Tắt, 1: Sáng trắng, 2: Sáng vàng, 3: Đèn ngủ mờ

    def set_mode(self, mode):
        self.mode = mode
        self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        cx = self.width() / 2
        cy = self.height() / 2 - 14

        # Cấu hình màu theo 4 chế độ
        if self.mode == 1:  # Sáng trắng
            glow_rgb = (186, 230, 253)
            bulb_center = QColor(255, 255, 255)
            bulb_mid = QColor(224, 242, 254)
            bulb_edge = QColor(56, 189, 248)
            border_color = QColor(14, 165, 233)
            ray_color = QColor(14, 165, 233, 210)
            fil_color = QColor(2, 132, 199)
            glow_alpha = 155
            show_rays = True
            ray_len = 16
        elif self.mode == 2:  # Sáng vàng
            glow_rgb = (253, 224, 71)
            bulb_center = QColor(255, 251, 235)
            bulb_mid = QColor(254, 240, 138)
            bulb_edge = QColor(245, 158, 11)
            border_color = QColor(217, 119, 6)
            ray_color = QColor(245, 158, 11, 220)
            fil_color = QColor(180, 83, 9)
            glow_alpha = 175
            show_rays = True
            ray_len = 18
        elif self.mode == 3:  # Đèn ngủ mờ
            glow_rgb = (251, 146, 60)
            bulb_center = QColor(255, 237, 213)
            bulb_mid = QColor(253, 186, 116, 200)
            bulb_edge = QColor(234, 88, 12, 175)
            border_color = QColor(194, 65, 12)
            ray_color = QColor(234, 88, 12, 110)
            fil_color = QColor(154, 52, 18)
            glow_alpha = 95
            show_rays = True
            ray_len = 8
        else:  # Tắt
            glow_rgb = None
            bulb_center = QColor(248, 250, 252)
            bulb_mid = QColor(226, 232, 240)
            bulb_edge = QColor(203, 213, 225)
            border_color = QColor(148, 163, 184)
            ray_color = None
            fil_color = QColor(148, 163, 184)
            glow_alpha = 0
            show_rays = False
            ray_len = 0

        # Hào quang nền
        if glow_rgb:
            r, g, b = glow_rgb
            glow = QRadialGradient(cx, cy, 88)
            glow.setColorAt(0.0, QColor(r, g, b, glow_alpha))
            glow.setColorAt(0.55, QColor(r, g, b, int(glow_alpha * 0.45)))
            glow.setColorAt(1.0, QColor(r, g, b, 0))
            p.setBrush(QBrush(glow))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(cx, cy), 88, 88)

        # Tia sáng
        if show_rays and ray_color:
            ray_pen = QPen(ray_color, 3.2)
            ray_pen.setCapStyle(Qt.RoundCap)
            p.setPen(ray_pen)
            for i in range(8):
                deg = i * 45
                if 70 < deg < 110:
                    continue
                rad = math.radians(deg)
                r1 = 48
                r2 = r1 + ray_len
                p.drawLine(
                    QPointF(cx + math.cos(rad) * r1, cy + math.sin(rad) * r1),
                    QPointF(cx + math.cos(rad) * r2, cy + math.sin(rad) * r2),
                )

        # Bầu thủy tinh
        bulb_grad = QRadialGradient(cx - 10, cy - 12, 50)
        bulb_grad.setColorAt(0.0, bulb_center)
        bulb_grad.setColorAt(0.55, bulb_mid)
        bulb_grad.setColorAt(1.0, bulb_edge)
        p.setBrush(QBrush(bulb_grad))
        p.setPen(QPen(border_color, 2.3))
        p.drawEllipse(QPointF(cx, cy), 38, 38)

        # Cổ bóng đèn
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(cx - 18, cy + 22, 36, 24), 6, 6)
        p.setPen(QPen(border_color, 2.3))
        p.drawLine(QPointF(cx - 18, cy + 28), QPointF(cx - 18, cy + 44))
        p.drawLine(QPointF(cx + 18, cy + 28), QPointF(cx + 18, cy + 44))

        # Dây tóc
        fil_pen = QPen(fil_color, 2.2)
        fil_pen.setCapStyle(Qt.RoundCap)
        p.setPen(fil_pen)
        p.drawLine(QPointF(cx - 9, cy + 42), QPointF(cx - 9, cy + 10))
        p.drawLine(QPointF(cx + 9, cy + 42), QPointF(cx + 9, cy + 10))
        p.drawArc(QRectF(cx - 9, cy + 1, 18, 16), 0, 180 * 16)

        # Đui đèn
        p.setPen(Qt.NoPen)
        for idx in range(3):
            y = cy + 45 + idx * 7.5
            p.setBrush(QColor(100, 116, 139) if idx % 2 == 0 else QColor(148, 163, 184))
            p.drawRoundedRect(QRectF(cx - 16 + idx * 1.5, y, 32 - idx * 3, 6), 3, 3)
        p.setBrush(QColor(71, 85, 105))
        p.drawRoundedRect(QRectF(cx - 9, cy + 68, 18, 5.5), 2.5, 2.5)


# ======================= 2. QUẠT THÔNG MINH (PHUN SƯƠNG + ĐẢO GIÓ) =======================
class FanWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 195)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.is_on = True
        self.speed = 2
        self.mist_on = True
        self.swing_on = False
        self.angle = 0.0
        self.swing_phase = 0.0
        self.mist_drops = [
            [random.uniform(-45, 45), random.uniform(-60, 0), random.uniform(1.2, 2.8), random.uniform(2.5, 5.0)]
            for _ in range(18)
        ]

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.animate)
        self.timer.start(25)

    def set_state(self, is_on, speed, mist_on, swing_on):
        self.is_on = is_on
        self.speed = speed
        self.mist_on = mist_on
        self.swing_on = swing_on
        self.update()

    def animate(self):
        changed = False
        if self.is_on and self.speed > 0:
            step_map = {1: 4.5, 2: 9.0, 3: 15.5}
            self.angle = (self.angle + step_map.get(self.speed, 6.0)) % 360
            changed = True
        if self.is_on and self.swing_on:
            self.swing_phase = (self.swing_phase + 0.06) % (2 * math.pi)
            changed = True
        if self.is_on and self.mist_on:
            for d in self.mist_drops:
                d[1] += d[2]
                d[0] += math.sin(d[1] * 0.1) * 0.8
                if d[1] > 76:
                    d[0] = random.uniform(-42, 42)
                    d[1] = random.uniform(-22, 6)
                    d[2] = random.uniform(1.3, 2.9)
            changed = True
        if changed:
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        offset_x = math.sin(self.swing_phase) * 14 if (self.is_on and self.swing_on) else 0
        cx = self.width() / 2 + offset_x
        cy = self.height() / 2 - 4

        # Nền vòng lồng quạt
        bg_color = QColor(224, 242, 254) if self.is_on else QColor(241, 245, 249)
        ring_color = QColor(14, 165, 233) if self.is_on else QColor(148, 163, 184)
        p.setBrush(bg_color)
        p.setPen(QPen(ring_color, 3.0))
        p.drawEllipse(QPointF(cx, cy), 68, 68)

        # Vòng lồng trong
        p.setBrush(Qt.NoBrush)
        p.setPen(QPen(QColor(186, 230, 253) if self.is_on else QColor(203, 213, 225), 1.6))
        p.drawEllipse(QPointF(cx, cy), 50, 50)

        # Vòng gió xoay bên ngoài
        if self.is_on:
            swirl_pen = QPen(QColor(56, 189, 248, 150), 2.8)
            swirl_pen.setCapStyle(Qt.RoundCap)
            p.setPen(swirl_pen)
            p.drawArc(QRectF(cx - 78, cy - 78, 156, 156), int((-self.angle) * 16), 55 * 16)
            p.drawArc(QRectF(cx - 78, cy - 78, 156, 156), int((-self.angle + 180) * 16), 55 * 16)

        # Cánh quạt quay
        p.save()
        p.translate(cx, cy)
        p.rotate(self.angle)
        blade_color = QColor(2, 132, 199) if self.is_on else QColor(148, 163, 184)
        for _ in range(3):
            p.setBrush(blade_color)
            p.setPen(Qt.NoPen)
            p.drawEllipse(QRectF(-14, -56, 28, 50))
            p.rotate(120)
        p.restore()

        # Tâm trục
        p.setBrush(QColor(255, 255, 255))
        p.setPen(QPen(ring_color, 3.0))
        p.drawEllipse(QPointF(cx, cy), 15, 15)
        p.setBrush(QColor(6, 182, 212) if (self.is_on and self.mist_on) else ring_color)
        p.setPen(Qt.NoPen)
        p.drawEllipse(QPointF(cx, cy), 6.5, 6.5)

        # Hiệu ứng hạt phun sương
        if self.is_on and self.mist_on:
            p.setPen(Qt.NoPen)
            for dx, dy, _, radius in self.mist_drops:
                alpha = max(0, min(180, int(190 - dy * 1.8)))
                p.setBrush(QColor(34, 211, 238, alpha))
                p.drawEllipse(QPointF(cx + dx, cy + dy + 22), radius, radius)


# ======================= 3. MÁY LẠNH 2 CHIỀU (LÀM LẠNH / SƯỞI) =======================
class AcWidget(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(200, 195)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.is_on = True
        self.mode = "cool"  # "cool" hoặc "heat"
        self.temp = 24
        self.phase = 0.0

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.wave_step)
        self.timer.start(40)

    def set_state(self, is_on, mode, temp):
        self.is_on = is_on
        self.mode = mode
        self.temp = temp
        self.update()

    def wave_step(self):
        if self.is_on:
            self.phase = (self.phase + 0.16) % (2 * math.pi)
            self.update()

    def paintEvent(self, event):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)

        w, h = self.width(), self.height()
        unit_w = min(w - 28, 225)
        unit_h = 74
        x = (w - unit_w) / 2
        y = h / 2 - 48

        is_heat = self.mode == "heat"
        accent = QColor(249, 115, 22) if is_heat else QColor(14, 165, 233)
        led_text_color = QColor(251, 146, 60) if is_heat else QColor(56, 189, 248)

        # Thân dàn lạnh
        body_grad = QLinearGradient(x, y, x, y + unit_h)
        body_grad.setColorAt(0.0, QColor(255, 255, 255))
        body_grad.setColorAt(1.0, QColor(226, 232, 240))
        p.setBrush(QBrush(body_grad))
        p.setPen(QPen(accent if self.is_on else QColor(148, 163, 184), 2.4))
        p.drawRoundedRect(QRectF(x, y, unit_w, unit_h), 14, 14)

        # Khe thổi gió
        p.setBrush(QColor(51, 65, 85) if self.is_on else QColor(148, 163, 184))
        p.setPen(Qt.NoPen)
        p.drawRoundedRect(QRectF(x + 18, y + unit_h - 16, unit_w - 36, 9), 4.5, 4.5)

        if self.is_on:
            # Màn hình LED nhiệt độ
            p.setBrush(QColor(15, 23, 42))
            p.drawRoundedRect(QRectF(x + unit_w - 64, y + 16, 48, 25), 6, 6)
            p.setPen(led_text_color)
            p.setFont(QFont("Segoe UI", 10, QFont.Bold))
            p.drawText(QRectF(x + unit_w - 64, y + 16, 48, 25), Qt.AlignCenter, f"{self.temp}°")

            # Đèn LED trạng thái
            p.setBrush(QColor(249, 115, 22) if is_heat else QColor(34, 197, 94))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(x + 24, y + 28), 4.8, 4.8)

            # Icon nhỏ góc trái cạnh đèn
            p.setPen(accent)
            p.setFont(QFont("Segoe UI", 9, QFont.Bold))
            p.drawText(QRectF(x + 36, y + 18, 80, 20), Qt.AlignVCenter, "SƯỞI" if is_heat else "LẠNH")

            # Luồng gió lạnh (xanh) hoặc khí ấm (cam)
            for i in range(4):
                gx = x + 32 + i * ((unit_w - 64) / 3)
                shift = math.sin(self.phase + i * 0.9) * 7
                alpha = int(130 + 80 * math.cos(self.phase + i))
                air_color = QColor(249, 115, 22, alpha) if is_heat else QColor(14, 165, 233, alpha)
                air_pen = QPen(air_color, 3.2)
                air_pen.setCapStyle(Qt.RoundCap)
                p.setPen(air_pen)
                if is_heat:
                    # Gió ấm tỏa lượn sóng nhẹ
                    p.drawLine(QPointF(gx, y + unit_h + 10), QPointF(gx + shift, y + unit_h + 52))
                else:
                    # Gió lạnh xiên xuống mát mẻ
                    p.drawLine(QPointF(gx, y + unit_h + 10), QPointF(gx + shift - 8, y + unit_h + 52))
        else:
            p.setBrush(QColor(203, 213, 225))
            p.setPen(Qt.NoPen)
            p.drawEllipse(QPointF(x + 24, y + 28), 4.8, 4.8)


# ======================= HÀM TIỆN ÍCH =======================
def create_card(radius=18, blur=24, alpha=18):
    card = QFrame()
    card.setObjectName("Card")
    shadow = QGraphicsDropShadowEffect()
    shadow.setBlurRadius(blur)
    shadow.setXOffset(0)
    shadow.setYOffset(5)
    shadow.setColor(QColor(15, 23, 42, alpha))
    card.setGraphicsEffect(shadow)
    return card


def style_badge(label, is_on, text_on="Đang bật", text_off="Đang tắt", custom_style=None):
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


# ======================= CỬA SỔ CHÍNH FULL MÀN HÌNH =======================
class SmartHomeWindow(QMainWindow):
    LAMP_MODES = [
        ("Tắt", "Nhấn để bật Sáng trắng", "#334155"),
        ("Sáng trắng", "Nhấn để chuyển Sáng vàng", "#0284C7"),
        ("Sáng vàng", "Nhấn để chuyển Đèn ngủ", "#D97706"),
        ("Đèn ngủ (mờ)", "Nhấn để Tắt đèn", "#EA580C"),
    ]

    def __init__(self):
        super().__init__()
        self.setWindowTitle("Smart Home Dashboard - Điều khiển 3 thiết bị")
        self.resize(1240, 720)

        # Trạng thái thiết bị
        self.lamp_mode = 2  # 0: Tắt, 1: Trắng, 2: Vàng, 3: Ngủ
        self.fan_on = True
        self.fan_speed = 2
        self.fan_mist = True
        self.fan_swing = False
        self.ac_on = True
        self.ac_mode = "cool"  # "cool" hoặc "heat"
        self.ac_temp = 24

        self.setStyleSheet("""
            QMainWindow, QWidget#Root {
                background-color: #EEF2F6;
                font-family: 'Segoe UI';
            }
            QFrame#Card {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 18px;
            }
            QFrame#HeaderBar {
                background-color: #FFFFFF;
                border: 1px solid #E2E8F0;
                border-radius: 16px;
            }
            QLabel#CardTitle {
                color: #0F172A;
                font-size: 18px;
                font-weight: bold;
            }
            QLabel#SectionTitle {
                color: #0F172A;
                font-size: 14px;
                font-weight: bold;
            }
            QLabel#SubText {
                color: #64748B;
                font-size: 12px;
                font-weight: 600;
            }
            QLabel#ValueText {
                color: #0F172A;
                font-size: 13px;
                font-weight: bold;
            }
            QPushButton#ActionBtn {
                border-radius: 10px;
                padding: 8px 14px;
                font-size: 12px;
                font-weight: bold;
                border: 1px solid #CBD5E1;
                background-color: #F8FAFC;
                color: #0F172A;
            }
            QPushButton#ActionBtn:hover {
                background-color: #E2E8F0;
            }
            QPushButton#SceneBtn {
                border-radius: 12px;
                padding: 12px 10px;
                font-size: 13px;
                font-weight: bold;
                border: 1px solid #E2E8F0;
                background-color: #F8FAFC;
                color: #1E293B;
            }
            QPushButton#SceneBtn:hover {
                background-color: #E0F2FE;
                border-color: #38BDF8;
                color: #0369A1;
            }
            QPushButton#StepBtn {
                border-radius: 10px;
                font-size: 18px;
                font-weight: bold;
                background-color: #F1F5F9;
                color: #0F172A;
                border: 1px solid #CBD5E1;
                min-width: 44px;
                min-height: 38px;
            }
            QPushButton#StepBtn:hover {
                background-color: #E2E8F0;
            }
            QListWidget#LogList {
                background-color: #F8FAFC;
                border: 1px solid #E2E8F0;
                border-radius: 10px;
                padding: 6px;
                font-size: 12px;
                color: #334155;
            }
            QListWidget#LogList::item {
                padding: 4px 6px;
                border-bottom: 1px solid #E2E8F0;
            }
        """)

        root = QWidget()
        root.setObjectName("Root")
        self.setCentralWidget(root)

        main_layout = QVBoxLayout(root)
        main_layout.setContentsMargins(24, 18, 24, 20)
        main_layout.setSpacing(16)

        # 1. HEADER BAR (Cố định chiều cao - không bao giờ bị kéo giãn!)
        main_layout.addWidget(self.build_header(), 0)

        # 2. HÀNG 3 THẺ THIẾT BỊ (Chiếm phần lớn màn hình)
        cards_row = QHBoxLayout()
        cards_row.setSpacing(18)
        cards_row.addWidget(self.build_lamp_card(), 1)
        cards_row.addWidget(self.build_fan_card(), 1)
        cards_row.addWidget(self.build_ac_card(), 1)
        main_layout.addLayout(cards_row, 5)

        # 3. KHU VỰC DƯỚI: NGỮ CẢNH NHANH + NHẬT KÝ HOẠT ĐỘNG
        bottom_row = QHBoxLayout()
        bottom_row.setSpacing(18)
        bottom_row.addWidget(self.build_scenes_card(), 2)
        bottom_row.addWidget(self.build_log_card(), 3)
        main_layout.addLayout(bottom_row, 2)

        # Đồng hồ chạy real-time
        self.clock_timer = QTimer(self)
        self.clock_timer.timeout.connect(self.update_clock)
        self.clock_timer.start(1000)
        self.update_clock()

        self.sync_ui()
        self.add_log("Hệ thống sẵn sàng – Đã kết nối 3 thiết bị.")

    # ---------- Header ----------
    def build_header(self):
        bar = QFrame()
        bar.setObjectName("HeaderBar")
        bar.setFixedHeight(74)
        shadow = QGraphicsDropShadowEffect()
        shadow.setBlurRadius(20)
        shadow.setYOffset(4)
        shadow.setColor(QColor(15, 23, 42, 16))
        bar.setGraphicsEffect(shadow)

        row = QHBoxLayout(bar)
        row.setContentsMargins(22, 10, 22, 10)
        row.setSpacing(14)

        title_col = QVBoxLayout()
        title_col.setSpacing(2)
        title = QLabel("Bảng điều khiển Smart Home")
        title.setStyleSheet("color:#0F172A; font-size:20px; font-weight:bold;")
        self.clock_label = QLabel()
        self.clock_label.setStyleSheet("color:#64748B; font-size:12px; font-weight:600;")
        title_col.addWidget(title)
        title_col.addWidget(self.clock_label)
        row.addLayout(title_col)

        row.addStretch()

        self.summary_badge = QLabel()
        self.summary_badge.setFixedHeight(36)
        self.summary_badge.setAlignment(Qt.AlignCenter)
        self.summary_badge.setStyleSheet(
            "background:#EFF6FF; color:#1D4ED8; font-size:12px; font-weight:bold; "
            "padding:0px 16px; border-radius:18px; border:1px solid #BFDBFE;"
        )
        row.addWidget(self.summary_badge)

        all_on_btn = QPushButton("Bật tất cả")
        all_on_btn.setObjectName("ActionBtn")
        all_on_btn.setStyleSheet(
            "border-radius:10px; padding:8px 14px; font-size:12px; font-weight:bold; "
            "border:none; background:#0D9488; color:#FFFFFF;"
        )
        all_on_btn.clicked.connect(self.turn_all_on)

        all_off_btn = QPushButton("Tắt tất cả")
        all_off_btn.setObjectName("ActionBtn")
        all_off_btn.setStyleSheet(
            "border-radius:10px; padding:8px 14px; font-size:12px; font-weight:bold; "
            "border:none; background:#EF4444; color:#FFFFFF;"
        )
        all_off_btn.clicked.connect(self.turn_all_off)

        row.addWidget(all_on_btn)
        row.addWidget(all_off_btn)
        return bar

    # ---------- Thẻ 1: Đèn (1 nút 4 chế độ) ----------
    def build_lamp_card(self):
        card = create_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()
        lbl = QLabel("Đèn thông minh")
        lbl.setObjectName("CardTitle")
        self.lamp_badge = QLabel()
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(self.lamp_badge)
        layout.addLayout(top)

        self.lamp_widget = LampWidget()
        layout.addWidget(self.lamp_widget, 1)

        # Hàng hiển thị chấm chỉ báo 4 chế độ
        chips_row = QHBoxLayout()
        chips_row.setSpacing(6)
        self.lamp_chips = []
        for name in ("Tắt", "Trắng", "Vàng", "Ngủ"):
            chip = QLabel(name)
            chip.setAlignment(Qt.AlignCenter)
            chip.setFixedHeight(26)
            self.lamp_chips.append(chip)
            chips_row.addWidget(chip)
        layout.addLayout(chips_row)

        info = QHBoxLayout()
        s = QLabel("Chế độ hiện tại")
        s.setObjectName("SubText")
        self.lamp_val = QLabel()
        self.lamp_val.setObjectName("ValueText")
        info.addWidget(s)
        info.addStretch()
        info.addWidget(self.lamp_val)
        layout.addLayout(info)

        # 1 nút nhấn duy nhất chuyển 4 chế độ
        self.lamp_cycle_btn = QPushButton()
        self.lamp_cycle_btn.setFixedHeight(44)
        self.lamp_cycle_btn.setCursor(Qt.PointingHandCursor)
        self.lamp_cycle_btn.clicked.connect(self.cycle_lamp_mode)
        layout.addWidget(self.lamp_cycle_btn)
        return card

    # ---------- Thẻ 2: Quạt thông minh (Phun sương + Đảo gió) ----------
    def build_fan_card(self):
        card = create_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()
        lbl = QLabel("Quạt thông minh")
        lbl.setObjectName("CardTitle")
        self.fan_badge = QLabel()
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(self.fan_badge)
        layout.addLayout(top)

        self.fan_widget = FanWidget()
        layout.addWidget(self.fan_widget, 1)

        # Hàng chọn tốc độ 1-2-3
        info = QHBoxLayout()
        s = QLabel("Tốc độ gió")
        s.setObjectName("SubText")
        self.fan_val = QLabel()
        self.fan_val.setObjectName("ValueText")
        info.addWidget(s)
        info.addStretch()
        info.addWidget(self.fan_val)
        layout.addLayout(info)

        speeds = QHBoxLayout()
        speeds.setSpacing(8)
        self.speed_btns = []
        for lv in (1, 2, 3):
            b = QPushButton(f"Mức {lv}")
            b.setFixedHeight(34)
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _, level=lv: self.set_fan_speed(level))
            self.speed_btns.append(b)
            speeds.addWidget(b)
        layout.addLayout(speeds)

        # Nút tính năng thông minh: Phun sương & Đảo gió
        smart_row = QHBoxLayout()
        smart_row.setSpacing(8)
        self.mist_btn = QPushButton("💧 Phun sương")
        self.mist_btn.setFixedHeight(34)
        self.mist_btn.setCursor(Qt.PointingHandCursor)
        self.mist_btn.clicked.connect(self.toggle_fan_mist)

        self.swing_btn = QPushButton("↔ Đảo gió")
        self.swing_btn.setFixedHeight(34)
        self.swing_btn.setCursor(Qt.PointingHandCursor)
        self.swing_btn.clicked.connect(self.toggle_fan_swing)
        smart_row.addWidget(self.mist_btn)
        smart_row.addWidget(self.swing_btn)
        layout.addLayout(smart_row)

        # Bật / Tắt quạt
        btns = QHBoxLayout()
        btns.setSpacing(10)
        self.fan_off_btn = QPushButton("Tắt")
        self.fan_on_btn = QPushButton("Bật")
        self.fan_off_btn.setFixedHeight(38)
        self.fan_on_btn.setFixedHeight(38)
        self.fan_off_btn.clicked.connect(lambda: self.set_fan(False))
        self.fan_on_btn.clicked.connect(lambda: self.set_fan(True))
        btns.addWidget(self.fan_off_btn)
        btns.addWidget(self.fan_on_btn)
        layout.addLayout(btns)
        return card

    # ---------- Thẻ 3: Máy lạnh (Làm lạnh & Sưởi ấm) ----------
    def build_ac_card(self):
        card = create_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(22, 18, 22, 20)
        layout.setSpacing(12)

        top = QHBoxLayout()
        lbl = QLabel("Máy lạnh 2 chiều")
        lbl.setObjectName("CardTitle")
        self.ac_badge = QLabel()
        top.addWidget(lbl)
        top.addStretch()
        top.addWidget(self.ac_badge)
        layout.addLayout(top)

        self.ac_widget = AcWidget()
        layout.addWidget(self.ac_widget, 1)

        # Nút chọn chế độ Làm lạnh / Sưởi ấm
        mode_row = QHBoxLayout()
        mode_row.setSpacing(8)
        self.cool_btn = QPushButton("❄ Làm lạnh")
        self.cool_btn.setFixedHeight(34)
        self.cool_btn.setCursor(Qt.PointingHandCursor)
        self.cool_btn.clicked.connect(lambda: self.set_ac_mode("cool"))

        self.heat_btn = QPushButton("🔥 Sưởi ấm")
        self.heat_btn.setFixedHeight(34)
        self.heat_btn.setCursor(Qt.PointingHandCursor)
        self.heat_btn.clicked.connect(lambda: self.set_ac_mode("heat"))
        mode_row.addWidget(self.cool_btn)
        mode_row.addWidget(self.heat_btn)
        layout.addLayout(mode_row)

        # Chỉnh nhiệt độ - / +
        temp_row = QHBoxLayout()
        temp_row.setSpacing(10)
        minus_btn = QPushButton("−")
        plus_btn = QPushButton("+")
        minus_btn.setObjectName("StepBtn")
        plus_btn.setObjectName("StepBtn")
        minus_btn.clicked.connect(lambda: self.change_temp(-1))
        plus_btn.clicked.connect(lambda: self.change_temp(1))

        self.ac_temp_label = QLabel()
        self.ac_temp_label.setAlignment(Qt.AlignCenter)
        self.ac_temp_label.setStyleSheet("color:#0F172A; font-size:22px; font-weight:bold;")

        temp_row.addWidget(minus_btn)
        temp_row.addWidget(self.ac_temp_label, 1)
        temp_row.addWidget(plus_btn)
        layout.addLayout(temp_row)

        # Bật / Tắt máy lạnh
        btns = QHBoxLayout()
        btns.setSpacing(10)
        self.ac_off_btn = QPushButton("Tắt")
        self.ac_on_btn = QPushButton("Bật")
        self.ac_off_btn.setFixedHeight(38)
        self.ac_on_btn.setFixedHeight(38)
        self.ac_off_btn.clicked.connect(lambda: self.set_ac(False))
        self.ac_on_btn.clicked.connect(lambda: self.set_ac(True))
        btns.addWidget(self.ac_off_btn)
        btns.addWidget(self.ac_on_btn)
        layout.addLayout(btns)
        return card

    # ---------- Ngữ cảnh nhanh ----------
    def build_scenes_card(self):
        card = create_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        t = QLabel("Ngữ cảnh nhanh")
        t.setObjectName("SectionTitle")
        layout.addWidget(t)

        row1 = QHBoxLayout()
        row1.setSpacing(10)
        b_guest = QPushButton("☀ Tiếp khách\n(Trắng • Quạt 2 • Lạnh 24°C)")
        b_guest.setObjectName("SceneBtn")
        b_guest.clicked.connect(self.scene_guest)

        b_nap = QPushButton("🌤 Nghỉ trưa\n(Tắt đèn • Quạt 1 • Phun sương)")
        b_nap.setObjectName("SceneBtn")
        b_nap.clicked.connect(self.scene_nap)
        row1.addWidget(b_guest)
        row1.addWidget(b_nap)
        layout.addLayout(row1)

        row2 = QHBoxLayout()
        row2.setSpacing(10)
        b_sleep = QPushButton("🌙 Ban đêm\n(Đèn ngủ • Sưởi 25°C)")
        b_sleep.setObjectName("SceneBtn")
        b_sleep.clicked.connect(self.scene_sleep)

        b_away = QPushButton("🚪 Rời nhà\n(Tắt toàn bộ thiết bị)")
        b_away.setObjectName("SceneBtn")
        b_away.clicked.connect(self.turn_all_off)
        row2.addWidget(b_sleep)
        row2.addWidget(b_away)
        layout.addLayout(row2)
        return card

    # ---------- Nhật ký hoạt động ----------
    def build_log_card(self):
        card = create_card()
        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        top = QHBoxLayout()
        t = QLabel("Nhật ký điều khiển")
        t.setObjectName("SectionTitle")
        clear_btn = QPushButton("Xóa nhật ký")
        clear_btn.setStyleSheet(
            "border:none; background:transparent; color:#64748B; font-size:12px; font-weight:bold;"
        )
        clear_btn.setCursor(Qt.PointingHandCursor)
        clear_btn.clicked.connect(lambda: self.log_list.clear())
        top.addWidget(t)
        top.addStretch()
        top.addWidget(clear_btn)
        layout.addLayout(top)

        self.log_list = QListWidget()
        self.log_list.setObjectName("LogList")
        layout.addWidget(self.log_list, 1)
        return card

    # ---------- Xử lý sự kiện ----------
    def update_clock(self):
        now = datetime.now()
        self.clock_label.setText(now.strftime("%d/%m/%Y  •  %H:%M:%S"))

    def add_log(self, message):
        ts = datetime.now().strftime("%H:%M:%S")
        self.log_list.insertItem(0, f"[{ts}]  {message}")
        if self.log_list.count() > 25:
            self.log_list.takeItem(self.log_list.count() - 1)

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

    def sync_ui(self):
        # --- Đèn ---
        self.lamp_widget.set_mode(self.lamp_mode)
        mode_name, next_hint, btn_color = self.LAMP_MODES[self.lamp_mode]
        self.lamp_val.setText(mode_name)
        style_badge(self.lamp_badge, self.lamp_mode != 0, text_on=mode_name, text_off="Đang tắt")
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

        # --- Quạt ---
        speed_names = {1: "Nhẹ", 2: "Vừa", 3: "Mạnh"}
        self.fan_widget.set_state(self.fan_on, self.fan_speed, self.fan_mist, self.fan_swing)
        self.fan_val.setText(speed_names[self.fan_speed] if self.fan_on else "Tắt")
        style_badge(self.fan_badge, self.fan_on, text_on="Đang bật", text_off="Đang tắt")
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

        # --- Máy lạnh ---
        self.ac_widget.set_state(self.ac_on, self.ac_mode, self.ac_temp)
        self.ac_temp_label.setText(f"{self.ac_temp} °C")
        is_heat = self.ac_mode == "heat"
        ac_active_color = "#F97316" if is_heat else "#0284C7"
        style_badge(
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

        # Tổng số thiết bị đang bật
        active_count = sum([self.lamp_mode != 0, self.fan_on, self.ac_on])
        self.summary_badge.setText(f"Đang bật: {active_count} / 3 thiết bị")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    win = SmartHomeWindow()
    win.showMaximized()  # Mở sẵn chế độ full màn hình cân đối
    sys.exit(app.exec_())

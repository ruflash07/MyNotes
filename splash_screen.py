"""
MyNotes - Splash Screen
Animated splash screen shown on startup.
"""

from PyQt6.QtWidgets import QSplashScreen, QWidget, QVBoxLayout, QLabel, QProgressBar
from PyQt6.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve, pyqtProperty, QRect
from PyQt6.QtGui import QPainter, QColor, QLinearGradient, QFont, QBrush, QPen, QRadialGradient


class SplashScreen(QWidget):
    """Custom animated splash screen."""

    def __init__(self):
        super().__init__()
        self._progress = 0
        self._alpha = 0
        self._dot_offset = 0
        self.setWindowFlags(
            Qt.WindowType.FramelessWindowHint |
            Qt.WindowType.WindowStaysOnTopHint |
            Qt.WindowType.SplashScreen
        )
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self.setFixedSize(480, 320)

        # Center on screen
        from PyQt6.QtWidgets import QApplication
        screen = QApplication.primaryScreen().geometry()
        x = (screen.width() - self.width()) // 2
        y = (screen.height() - self.height()) // 2
        self.move(x, y)

        # Animations
        self._fade_timer = QTimer()
        self._fade_timer.timeout.connect(self._do_fade)
        self._fade_timer.start(16)

        self._progress_timer = QTimer()
        self._progress_timer.timeout.connect(self._do_progress)
        self._progress_timer.start(30)

        self._dot_timer = QTimer()
        self._dot_timer.timeout.connect(self._do_dots)
        self._dot_timer.start(80)

        self._status = "Initializing..."
        self._statuses = [
            "Loading database...",
            "Applying theme...",
            "Restoring session...",
            "Almost ready...",
        ]
        self._status_idx = 0
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._next_status)
        self._status_timer.start(600)

    def _do_fade(self):
        if self._alpha < 255:
            self._alpha = min(255, self._alpha + 8)
            self.update()

    def _do_progress(self):
        if self._progress < 100:
            self._progress += 1
            self.update()

    def _do_dots(self):
        self._dot_offset = (self._dot_offset + 1) % 3
        self.update()

    def _next_status(self):
        if self._status_idx < len(self._statuses):
            self._status = self._statuses[self._status_idx]
            self._status_idx += 1
            self.update()

    def is_ready(self) -> bool:
        return self._progress >= 100

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        w, h = self.width(), self.height()

        # Background card with rounded corners
        painter.setOpacity(self._alpha / 255.0)

        # Shadow effect
        for i in range(8):
            shadow_color = QColor(0, 0, 0, 20 - i * 2)
            painter.setBrush(QBrush(shadow_color))
            painter.setPen(Qt.PenStyle.NoPen)
            painter.drawRoundedRect(i, i, w - i, h - i, 20, 20)

        # Main background gradient
        grad = QLinearGradient(0, 0, w, h)
        grad.setColorAt(0.0, QColor(15, 15, 26))
        grad.setColorAt(1.0, QColor(22, 22, 45))
        painter.setBrush(QBrush(grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(0, 0, w, h, 20, 20)

        # Decorative glow circle
        glow = QRadialGradient(w * 0.7, h * 0.3, 120)
        glow.setColorAt(0.0, QColor(108, 99, 255, 40))
        glow.setColorAt(1.0, QColor(108, 99, 255, 0))
        painter.setBrush(QBrush(glow))
        painter.drawEllipse(int(w * 0.7 - 120), int(h * 0.3 - 120), 240, 240)

        # Logo circle
        logo_x, logo_y = w // 2 - 40, 60
        logo_grad = QLinearGradient(logo_x, logo_y, logo_x + 80, logo_y + 80)
        logo_grad.setColorAt(0, QColor(108, 99, 255))
        logo_grad.setColorAt(1, QColor(167, 139, 250))
        painter.setBrush(QBrush(logo_grad))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawEllipse(logo_x, logo_y, 80, 80)

        # "N" letter in logo
        painter.setPen(QPen(QColor(255, 255, 255), 3))
        font = QFont("Segoe UI", 28, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRect(logo_x, logo_y, 80, 80), Qt.AlignmentFlag.AlignCenter, "N")

        # App name
        painter.setPen(QColor(232, 232, 240))
        font = QFont("Segoe UI", 26, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(QRect(0, 155, w, 40), Qt.AlignmentFlag.AlignCenter, "My Notes")

        # Tagline
        painter.setPen(QColor(104, 104, 160))
        font = QFont("Segoe UI", 12)
        painter.setFont(font)
        painter.drawText(QRect(0, 195, w, 24), Qt.AlignmentFlag.AlignCenter,
                        "Your thoughts, beautifully organized")

        # Status text with animated dots
        dots = "." * (self._dot_offset + 1)
        status = self._status.rstrip(".") + dots
        painter.setPen(QColor(104, 104, 160))
        font = QFont("Segoe UI", 10)
        painter.setFont(font)
        painter.drawText(QRect(0, 240, w, 20), Qt.AlignmentFlag.AlignCenter, status)

        # Progress bar background
        bar_x, bar_y = 60, 268
        bar_w, bar_h = w - 120, 4
        painter.setBrush(QColor(30, 30, 48))
        painter.setPen(Qt.PenStyle.NoPen)
        painter.drawRoundedRect(bar_x, bar_y, bar_w, bar_h, 2, 2)

        # Progress fill
        fill_w = int(bar_w * self._progress / 100)
        if fill_w > 0:
            prog_grad = QLinearGradient(bar_x, bar_y, bar_x + fill_w, bar_y)
            prog_grad.setColorAt(0, QColor(108, 99, 255))
            prog_grad.setColorAt(1, QColor(167, 139, 250))
            painter.setBrush(QBrush(prog_grad))
            painter.drawRoundedRect(bar_x, bar_y, fill_w, bar_h, 2, 2)

        # Version
        painter.setPen(QColor(60, 60, 90))
        font = QFont("Segoe UI", 9)
        painter.setFont(font)
        painter.drawText(QRect(0, h - 24, w, 20), Qt.AlignmentFlag.AlignCenter, "v1.0.0  •  © 2025 MyNotes")

        painter.end()

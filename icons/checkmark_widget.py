from PySide6.QtCore import QPointF
from PySide6.QtGui import QPainter, QPen, QBrush, QColor
from icons.base_animated_icon import AnimatedIconBase


class CheckmarkWidget(AnimatedIconBase):
    def __init__(self, parent=None, duration=900):
        super().__init__(parent, duration)
        self.color = QColor("#7ac142")

    def paintEvent(self, event):
        painter = QPainter(self)
        painter.setRenderHint(QPainter.Antialiasing)

        size = min(self.width(), self.height())
        painter.scale(size / 100.0, size / 100.0)

        circle_progress = min(self._progress / self.circle_portion, 1.0)

        fill_start = self.circle_portion + self.fill_delay
        fill_progress = max((self._progress - fill_start) / (1 - fill_start), 0.0)
        fill_progress = min(fill_progress, 1.0)

        symbol_start = fill_start + self.symbol_delay
        symbol_progress = max((self._progress - symbol_start) / (1 - symbol_start), 0.0)
        symbol_progress = min(symbol_progress, 1.0)

        # fill fade (only start drawing after delay to avoid "pop")
        if fill_progress > 0:
            fill_color = QColor(self.color)
            fill_color.setAlpha(int(fill_progress * 255))
            painter.setBrush(QBrush(fill_color))
            painter.setPen(QPen())  # no outline when filling
            painter.drawEllipse(10, 10, 80, 80)

        # circle outline
        from math import cos, sin, pi
        circle_points = [
            QPointF(50 + 40 * cos((i / 60) * 2 * pi - pi/2),
                    50 + 40 * sin((i / 60) * 2 * pi - pi/2))
            for i in range(61)
        ]

        painter.setBrush(QBrush())
        painter.setPen(QPen(self.color, 4))
        self.draw_partial_polyline(painter, circle_points, circle_progress)

        # checkmark
        pen_color = QColor("white") if fill_progress > 0 else self.color
        painter.setPen(QPen(pen_color, 4))

        check_points = [
            QPointF(28, 52),
            QPointF(45, 68),
            QPointF(72, 32),
        ]
        self.draw_partial_polyline(painter, check_points, symbol_progress)
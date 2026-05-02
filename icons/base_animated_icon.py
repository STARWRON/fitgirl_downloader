from PySide6.QtWidgets import QWidget
from PySide6.QtCore import QPropertyAnimation, Property, QEasingCurve
from PySide6.QtGui import QPainterPath


class AnimatedIconBase(QWidget):
    def __init__(self, parent=None, duration=900):
        super().__init__(parent)
        self._progress = 0.0

        self.animation = QPropertyAnimation(self, b"progress")
        self.animation.setDuration(duration)
        self.animation.setStartValue(0.0)
        self.animation.setEndValue(1.0)
        self.animation.setEasingCurve(QEasingCurve.InOutCubic)

        # timing control
        self.circle_portion = 0.55
        self.fill_delay = 0.08
        self.symbol_delay = 0.05

    def setDuration(self, duration_ms):
        self.animation.setDuration(duration_ms)

    def start(self):
        self.animation.stop()
        self.setProgress(0.0)
        self.animation.start()

    def getProgress(self):
        return self._progress

    def setProgress(self, value):
        self._progress = max(0.0, min(1.0, float(value)))
        self.update()

    progress = Property(float, getProgress, setProgress)

    def draw_partial_polyline(self, painter, points, progress):
        if progress <= 0 or len(points) < 2:
            return

        total_segments = len(points) - 1
        scaled = progress * total_segments
        full_segments = int(scaled)
        remainder = scaled - full_segments

        path = QPainterPath()
        path.moveTo(points[0])

        for index in range(full_segments):
            path.lineTo(points[index + 1])

        if full_segments < total_segments:
            start = points[full_segments]
            end = points[full_segments + 1]
            interp_x = start.x() + (end.x() - start.x()) * remainder
            interp_y = start.y() + (end.y() - start.y()) * remainder
            path.lineTo(interp_x, interp_y)

        painter.drawPath(path)
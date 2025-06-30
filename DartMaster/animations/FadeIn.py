from PyQt6.QtCore import QPropertyAnimation, QEasingCurve, QTimer
from PyQt6.QtWidgets import QWidget, QGraphicsOpacityEffect, QHBoxLayout

def fade_in(widget: QWidget, duration=800):
    effect = QGraphicsOpacityEffect()
    widget.setGraphicsEffect(effect)
    effect.setOpacity(0.0)

    animation = QPropertyAnimation(effect, b"opacity")
    animation.setDuration(duration)
    animation.setStartValue(0.0)
    animation.setEndValue(1.0)
    animation.setEasingCurve(QEasingCurve.Type.InOutQuad)

    # ważne: po zakończeniu upewnij się, że opacity = 1
    def finalize():
        effect.setOpacity(1.0)

    animation.finished.connect(finalize)
    animation.start()

    # zapobiegamy GC
    widget._fade_anim = animation
    widget._fade_effect = effect
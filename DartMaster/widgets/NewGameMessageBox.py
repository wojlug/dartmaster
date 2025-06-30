from PyQt6.QtWidgets import QDialog, QFrame, QLabel, QDialogButtonBox, QVBoxLayout, QHBoxLayout
from PyQt6.QtCore    import Qt

class NewGameMessageBox(QDialog):
    def __init__(self, parent=None, text: str =''):
        super().__init__(parent, Qt.WindowType.FramelessWindowHint)
        self.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)

        # wewnętrzny panel, który narysuje QSS
        panel = QFrame(self)
        panel.setObjectName("panel") 

        # treść
        text_label = QLabel(text, panel)
        text_label.setWordWrap(True)

        panel.setMinimumSize(400, 200)

        buttons = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Yes | QDialogButtonBox.StandardButton.No,
            parent=panel
        )
        buttons.button(QDialogButtonBox.StandardButton.Yes).setText("Tak")
        buttons.button(QDialogButtonBox.StandardButton.No).setText("Nie")

        v_layout = QVBoxLayout(panel)
        v_layout.setContentsMargins(24, 24, 24, 24)
        v_layout.setSpacing(8)  # mniejsza przerwa między tekstami
        v_layout.addWidget(text_label)
        

        # przyciski wyrównane do prawej
        h_buttons = QHBoxLayout()
        h_buttons.addStretch()
        h_buttons.addWidget(buttons)
        v_layout.addLayout(h_buttons)

        # layout całego dialogu
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(panel)

        # sygnały
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)

    @classmethod
    def question(cls, parent=None, text: str = '') -> bool:
        """
        Wyświetla dialog z treścią `text`.
        Zwraca True, jeśli użytkownik kliknie „Tak”.
        """
        dlg = cls(parent, text)
        return dlg.exec() == QDialog.DialogCode.Accepted
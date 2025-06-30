from PyQt6.QtWidgets import QDialog, QWidget, QVBoxLayout, QCheckBox, QButtonGroup
from PyQt6.QtGui     import QIcon
from PyQt6.QtCore    import pyqtSignal
from user_interface.stats_window import Ui_Dialog
import sys
import os

from widgets.statistics_window.StatisticsTable import StatisticsTable
from widgets.statistics_window.GameProgressionPlot import GameProgressionPlot


class StatsDialogWindow(QDialog):
    def __init__(self, two_players: bool = False, parent=None):
        super().__init__(parent)

        # Inicjalizacja UI
        self.ui = Ui_Dialog()
        self.ui.setupUi(self)

        # Zamknięcie głównego okna zamyka też okno ze statystykami
        if parent is not None:
            parent.closed.connect(self.close)

       # Ustawienie ikony i tytułu okna
        BASE_DIR = sys.path[0]
        icon_path = os.path.join(BASE_DIR, "assets", "app_icon.ico")
        self.setWindowTitle("Statystyki")
        self.setWindowIcon(QIcon(icon_path))

        # Dodanie widgetu tabeli ze statystykami
        frame=self.findChild(QWidget, 'widget_stats_table')
        self.stats_table=StatisticsTable(show_p1 = True, show_p2 = False)
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.stats_table)

        # Dodanie widżetu z wykresem
        frame=self.findChild(QWidget, 'widget_plot')
        self.game_plot = GameProgressionPlot(two_players=False)
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.game_plot)

        # Inicjalizacja checkboxów graczy (domyślnie ukryte)
        cb1 = self.findChild(QCheckBox, "CB_player_1")
        cb2 = self.findChild(QCheckBox, "CB_player_2")
        cb1.hide()
        cb2.hide()

        # Podłączenie checkboxów z logiką tabeli ze statystykami
        cb1.toggled.connect(self.stats_table.set_show_p1)
        cb2.toggled.connect(self.stats_table.set_show_p2)


    def set_num_players(self, two_players) -> None:
        """
        Ustawia liczbę graczy w interfejsie:
        1) pokazywanie/ukrywanie checkboxów w zależności od trybu gry,
        2) narzucenie logiki wyboru (tylko jeden zaznaczony jednocześnie).
        """
        cb1 = self.findChild(QCheckBox, "CB_player_1")
        cb2 = self.findChild(QCheckBox, "CB_player_2")

        # Ukrycie lub pokazanie checkboxów
        self.toggle_ps_buttons(cb1, cb2, two_players)

        # Wymuszenie logiki wyłączności wyboru
        self.enforce_checkboxes_state(cb1, cb2)

    def toggle_ps_buttons(self, checkbox_1: QCheckBox, checkbox_2: QCheckBox, two_players: bool = False) -> None:
        """
        Ukrywa lub pokazuje checkboxy z graczami:
        - jeśli two_players=True: pokazuje oba checkboxy,
        - w przeciwnym razie: ukrywa je.
        """
        if two_players:
            checkbox_1.show()
            checkbox_2.show()
        else:
            checkbox_1.hide()
            checkbox_2.hide()


    def enforce_checkboxes_state(self, cb1: QCheckBox, cb2: QCheckBox) -> None:
        """
        Ustawia logikę checkboxów na stronie ze statystykami:
        - Tylko jeden może być zaznaczony w danej chwili.
        - Zawsze przynajmniej jeden jest zaznaczony.
        """
        self._cb_group = QButtonGroup(self)
        self._cb_group.setExclusive(True)
        self._cb_group.addButton(cb1)
        self._cb_group.addButton(cb2)

        # Jeśli żaden na start nie jest zaznaczony, ustaw pierwszy
        if not (cb1.isChecked() or cb2.isChecked()):
            cb1.setChecked(True)

    def toggle_dialog(self) -> None:
        """
        Przełącza widoczność tabeli (ukrywa/pokazuje).
        """
        visible = not self.isVisible()
        self.setVisible(visible)

    closed = pyqtSignal()
    def closeEvent(self, event) -> None:
        """
        Zdarzenie wywoływane przy zamykaniu okna:
        """
        super().closeEvent(event)
        self.closed.emit()

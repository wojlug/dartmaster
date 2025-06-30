import os
import sys
from PyQt6.QtWidgets import (QMainWindow, QApplication, QWidget, QSystemTrayIcon, 
                             QVBoxLayout)
from PyQt6.QtCore import pyqtSignal
from PyQt6.QtGui import QIcon

# Import plików UI
from user_interface.main_window import Ui_MainWindow

# Import widżetów
from widgets.DartBoardWidget import TarczaWidget
from widgets.ThrowTable import ThrowTable
from widgets.ScoreBoard import ScoreBoard
from widgets.StrategyTable import StrategyTable
from widgets.GameInfoWidget import GameInfoWidget
from widgets.NewGameMessageBox import NewGameMessageBox
from widgets.statistics_window.StatisticsDialogWindow import StatsDialogWindow

# Import animacji
from animations.FadeIn import fade_in


class MainWindow(QMainWindow):
    """
    Główne okno aplikacji DartMaster zawierające interfejs i logikę gry.

    Atrybuty:
        ui: Instancja wygenerowanej klasy Ui_MainWindow
        dart_board: Widżet wyświetlający tarczę do darta
        throw_table: Tabela rzutów wykonanych przez graczy
        score_board: Tablica wyników gry
        strategy_table: Widżet pokazujący strategię zamknięcia
        stats_dialog: Okno dialogowe ze statystykami gry i wykresem jej przebiegu
    """

    def __init__(self) -> None:
        super().__init__()

        # Inicjalizacja UI
        self.ui=Ui_MainWindow()
        self.ui.setupUi(self)

        self.stats_dialog = StatsDialogWindow(parent=self)

        # --- Inicjalizacja widgetów --- #

        # Dodanie widżetu tarczy
        frame=self.findChild(QWidget, 'widget_DartBoard')
        self.dart_board=TarczaWidget(two_players=False, main_window=self)
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.dart_board)

        # Dodanie widżetu tabelki z ruchami (domyślnie jeden gracz)
        frame=self.findChild(QWidget, 'widget_ThrowTable')
        self.throw_table = ThrowTable(two_players=False)
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.throw_table)

        # Dodanie widżetu tabelki z punktacją (domyślnie jeden gracz)
        frame=self.findChild(QWidget, 'widget_ScoreBoard')
        self.score_board=ScoreBoard(two_players=False)
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.score_board)

        # Dodanie widgetu z informacjami o grze (domyślnie jeden gracz)
        frame=self.findChild(QWidget, 'widget_info')
        self.info_widget=GameInfoWidget(two_players=False)
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.info_widget)

        # Dodanie widżetu z tabelką strategii
        frame=self.findChild(QWidget, 'widget_stategy')
        self.strategy_table = StrategyTable()
        if frame.layout() is None:
            frame.setLayout(QVBoxLayout())
        frame.layout().addWidget(self.strategy_table)

        # Podłączenie sygnału z tarczy do widgetów
        self.dart_board.state_changed.connect(self.throw_table.add_shot)
        self.dart_board.state_changed.connect(self.score_board.add_score)
        self.dart_board.state_changed.connect(self.info_widget.on_game_update)
        self.dart_board.state_changed.connect(self.strategy_table.add_strategy)
        self.dart_board.state_changed.connect(self.stats_dialog.stats_table.on_game_update)
        self.dart_board.state_changed.connect(self.stats_dialog.game_plot.on_game_update)
        #self.dart_board.state_changed.connect(self.stats_dialog.signal_receiver)


        # Podłączenie sygnału z okienka dialogowego
        self.stats_dialog.closed.connect(self.update_stats_button)

        # Podłączenie przycisków pod metody
        self.ui.pushButton_graj.clicked.connect(lambda: self.zmien_strone(1))
        self.ui.BackButton.clicked.connect(lambda: self.zmien_strone(0))
        self.ui.NewGameButton.clicked.connect(self.ask_clear_game)
        self.ui.StrategyButton.clicked.connect(self.toggle_strategy)
        self.ui.checkBox_Player2.clicked.connect(self.on_player2_clicked)
        self.ui.StatisticsButton.clicked.connect(self.toggle_stats)
        self.ui.SaveButton.clicked.connect(lambda: self.dart_board.save_game())
        self.ui.LoadButton.clicked.connect(lambda: self.dart_board.load_game())

        # Ustawienie strony startowej
        self.ui.stackedWidget.setCurrentIndex(0)

        # Inicjalizacja animacji przy włączeniu okna
        fade_in(self)


    def toggle_strategy(self) -> None:
        """
        Przełącza widoczność tabeli strategii i przekazuje stan do widżetu tarczy.
        """
        self.strategy_table.toggle_table()
        visible = self.strategy_table.isVisible()
        self.dart_board.show_strategy = visible
        self.dart_board.update()
        self.update_strategy_button()
        

    def update_strategy_button(self) -> None:
        """
        Uaktualnia tekst i styl przycisku strategii w zależności od jego widoczności.
        """
        if self.strategy_table.isVisible():
            self.ui.StrategyButton.setText("Ukryj strategię")
            self.ui.StrategyButton.setStyleSheet(f"""
                 QPushButton#StrategyButton {{
                    background-color:#E0DEDA;  
                    color: #C46765; 
                    font-size: 15px;                
                    font-weight: 600;
                    padding: 3px 6px;
                    border: 3px solid #C46765;
                    border-radius: 12px;
                }}

                QPushButton#StrategyButton:hover {{
                    background-color:rgb(199, 172, 172);
                }}
            """)
        else:
            self.ui.StrategyButton.setText("Pokaż strategię")
            self.ui.StrategyButton.setStyleSheet(f"""
                QPushButton#StrategyButton {{
                    background-color: #E0DEDA;   
                    font-size: 15px;                
                    font-weight: 600;
                    padding: 3px 6px;
                    border: 3px solid #5A8F86;
                    border-radius: 12px;
                }}

                QPushButton#StrategyButton:hover {{
                    background-color:rgb(133, 168, 162);
                }}
            """)

    def toggle_stats(self) -> None:
        """
        Przełącza widoczność okna statystyk i aktualizuje przycisk.
        """
        self.stats_dialog.toggle_dialog()
        self.update_stats_button()

    def update_stats_button(self) -> None:
        """
        Uaktualnia tekst i styl przycisku statystyk w zależności od widoczności okna.
        """
        if self.stats_dialog.isVisible():
            self.ui.StatisticsButton.setText("Ukryj Statystyki")
            self.ui.StatisticsButton.setStyleSheet(f"""
                 QPushButton#StatisticsButton {{
                    background-color:#E0DEDA;  
                    color: #C46765; 
                    font-size: 15px;                
                    font-weight: 600;
                    padding: 3px 6px;
                    border: 3px solid #C46765;
                    border-radius: 12px;
                }}

                QPushButton#StatisticsButton:hover {{
                    background-color:rgb(199, 172, 172);
                }}
            """)
        else:
            self.ui.StatisticsButton.setText("Pokaż statystyki")
            self.ui.StatisticsButton.setStyleSheet(f"""
                QPushButton#StatisticsButton {{
                    background-color: #E0DEDA;   
                    font-size: 15px;                
                    font-weight: 600;
                    padding: 3px 6px;
                    border: 3px solid #5A8F86;
                    border-radius: 12px;
                }}

                QPushButton#StatisticsButton:hover {{
                    background-color:rgb(133, 168, 162);
                }}
            """)
        

    def on_player2_clicked(self, checked: bool) -> None:
        """
        Pyta użytkownika o potwierdzenie przed zmianą liczby graczy.
        Jeśli odrzucone, przywraca poprzedni stan checkBox.
        """
        text = "<b>Czy na pewno chcesz zmienić liczbę graczy?</b><p style='font-size:16px; '>Spowoduje to <span style='color:#C46765;'>usunięcie </span>niezapisanej gry</p>"

        # stan sprzed kliknięcia to przeciwieństwo bieżącego
        orig_state = not checked

        if not NewGameMessageBox.question(self, text):
            # użytkownik kliknął "Nie" → revertujemy bez wywoływania sygnałów
            self.ui.checkBox_Player2.blockSignals(True)
            self.ui.checkBox_Player2.setChecked(orig_state)
            self.ui.checkBox_Player2.blockSignals(False)
            return
        self.change_player_count(checked)

    def change_player_count(self, two_players: bool) -> None:
        """
        Przełącza tryb gry między single-player a two-player i resetuje widżety.
        Parametr 'two_players' przekazany z on_player2_clicked: True = 2 graczy, False = 1 gracz
        """
        self.throw_table.set_num_players(two_players)
        self.score_board.set_num_players(two_players)
        self.info_widget.set_num_players(two_players)
        self.strategy_table.set_num_players(two_players)
        self.stats_dialog.set_num_players(two_players)
        self.stats_dialog.game_plot.set_num_players(two_players)

        self.dart_board.reset_game(two_players)
        self.strategy_table.reset_table()
        self.update_strategy_button()
        self.update_stats_button()
        self.dart_board.show_strategy = False
        self.stats_dialog.game_plot.reset_plot()
        self.stats_dialog.stats_table.reset_table()

    def zmien_strone(self, page: int) -> None:
        """
        Zmienia aktywną stronę w stackedWidget, inicjalizuje animację przy zmianie strony
        """
        self.ui.stackedWidget.setCurrentIndex(page)
        fade_in(self)

    def ask_clear_game(self, saved_game=False) -> None:
        """
        Pyta użytkownika o potwierdzenie rozpoczęcia nowej gry i tworzy nową grę, jeśli potwierdzi.
        """
        tekst = "<b>Czy na pewno chcesz zacząć nową grę?</b><p style='font-size:16px; '>Niezapisana gra zostanie <span style='color:#C46765;'>usunięta</span></p>"

        if NewGameMessageBox.question(self, tekst):
            self.info_widget.info_label.clear()
            self.info_widget.on_start()
            self.dart_board.reset_game(self.ui.checkBox_Player2.isChecked())
            self.score_board.build_table()
            self.throw_table.build_table()
            self.strategy_table.reset_table()
            self.stats_dialog.game_plot.reset_plot()

            self.update_strategy_button()
            self.update_stats_button()
            self.dart_board.show_strategy = False
            self.stats_dialog.stats_table.reset_table()

    closed = pyqtSignal()
    def closeEvent(self, event) -> None:
        """
        Zdarzenie wywoływane przy zamykaniu okna:
        """
        super().closeEvent(event)
        self.closed.emit()



# Wczytanie pliku .qss
def load_stylesheet(path: str) -> str:
    """
    Wczytuje plik stylów Qt (.qss) z podanej ścieżki.
    """
    with open(path, "r", encoding="utf-8") as f:
        return f.read()

BASE_DIR = sys.path[0]
style_path = os.path.join(BASE_DIR, "user_interface", "style.qss")
icon_path = os.path.join(BASE_DIR, "assets", "app_icon.ico")

# Inicjalizacja okna, ustawienie stylu aplikacji
app = QApplication(sys.argv)
stylesheet = load_stylesheet(style_path)
app.setStyle("Windows")
app.setStyleSheet(stylesheet)

window = MainWindow()
window.setWindowIcon(QIcon(icon_path))
window.setWindowTitle("DartMaster")

window.tray_icon = QSystemTrayIcon(window)
window.tray_icon.setIcon(QIcon(icon_path))

window.show()
app.exec()

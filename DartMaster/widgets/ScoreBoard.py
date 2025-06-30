from PyQt6.QtWidgets import ( QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QFrame )
from PyQt6.QtCore import Qt

class ScoreBoard(QTableWidget):
    """
    Tabela wyników gry. Obsługuje jedno- lub dwuosobowy tryb gry.
    """
    def __init__(self, two_players: bool = False):
        super().__init__()
        self.two_players = two_players
        self.setObjectName("ScoreBoard")

        # Umożliwienie stosowanie stylów QSS w tle widgetu, ustawienie ramki
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFrameShadow(QFrame.Shadow.Raised)

        # Zbudowanie tabeli
        self.build_table()
    

    def set_num_players(self, two_players: bool):
        """
        Zmienia liczbę graczy i przebudowuje tabelę jeśli zaszła zmiana.
        """
        if two_players == self.two_players:
            # bez zmian
            return
        
        # Zapisanie nowego stanu i odświeżenie tabeli
        self.two_players = two_players
        self.build_table()

    
    def build_table(self):
        """
        Konfiguruje strukturę tabeli: liczbę wierszy, kolumn, nagłówki
        oraz wartości początkowe (501 punktów, 0 rzutów).
        """
        # Określenie liczby wierszy wg stanu two_players
        num_players = 2 if self.two_players else 1
        rows = num_players
        columns = 2 # kolumny: [0] 'Punkty', [1] 'Liczba rzutów'

        # Wyłączenie interakcji użytkownika z tabelą
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

        #Reset zawartości i ustawienie wymiarów
        self.clearContents()
        self.setRowCount(rows)
        self.setColumnCount(columns)

        #Ustawienie nagłówków poziomych
        self.setHorizontalHeaderLabels(['Punkty', 'Liczba rzutów'])
        # Ustawienie nagłówków pionowych z nazwami graczy: ['Gracz 1', 'Gracz 2', ...]
        vertical_labels =  [f'Gracz {i+1}' for i in range(num_players)]
        self.setVerticalHeaderLabels(vertical_labels)

        # Konfiguracja poziomego nagłówka
        hh = self.horizontalHeader()
        hh.setStretchLastSection(False)
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionResizeMode(2, QHeaderView.ResizeMode.Stretch)
        hh.setSectionsClickable(False)
        hh.setHighlightSections(False)

        # Konfiguracja pionowego nagłówka
        vh = self.verticalHeader()
        vh.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        vh.setSectionsClickable(False)
        vh.setHighlightSections(False)

        # Wypełnienie komórek wartościami domyślnymi
        for i in range(rows):
            #Punkty (początkowo 501)
            points_item = QTableWidgetItem('501')
            points_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.setItem(i, 0, points_item)

            #Liczba rzutów (początkowo 0)
            throws_item = QTableWidgetItem('0')
            throws_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.setItem(i, 1, throws_item)

        
    def add_score(self, state: dict):
        """
        Aktualizuje komórki z punktami i liczbą rzutów na podstawie słownika z sygnału wysłanego przez tarczę.

        Sygnał jest postaci słownika z kluczami:
            - 'points_left_player_i': int  (punkty pozostałe dla gracza i)
            - 'throw_number_player_i': int (liczba rzutów gracza i)
        """
        num_players = 2 if self.two_players else 1

        for player in range(1, num_players + 1):
            # Pobranie wartości z przekazanego stanu
            pts = state.get(f'points_left_player_{player}')
            throws = state.get(f'throw_number_player_{player}', '')

            # Jeśli podano punkty, aktualizujemy komórkę [player-1, 0]
            if pts is not None:
                self.item(player-1, 0).setText(str(pts))

            # Jeśli podano liczbę rzutów, aktualizujemy komórkę [player-1, 1]
            if throws:
                current_item = self.item(player - 1, 1)
                current_value = int(current_item.text()) if current_item and current_item.text().isdigit() else 0
                total_throws = current_value + 1
                current_item.setText(str(total_throws))

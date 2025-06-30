from PyQt6.QtWidgets import (QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView, QFrame)
from PyQt6.QtCore import Qt


class ThrowTable(QTableWidget):
    """
    Tabela prezentująca kolejne rzuty w grze dla jednego lub dwóch graczy.

    Kolumny:
      0: numer rzutu
      1,2: wynik rzutu dla poszczególnych graczy
    """
    
    def __init__(self, two_players: bool = False):
        super().__init__(None)
        self.two_players = two_players
        self.setObjectName('ThrowTable')
        
        # Umożliwia stylowanie przez QSS, ustawienie ramki
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFrameShadow(QFrame.Shadow.Raised)
        
        # Zbudowanie tabeli
        self.build_table()

    def set_num_players(self, two_players: bool):
        """
        Ustawia liczbę graczy i przebudowuje tabelę, jeśli się zmieniła.
        """
        if two_players == self.two_players:
            # bez zmian
            return
        
        # Zapisanie nowego stanu i odświeżenie tabeli
        self.two_players = two_players
        self.build_table()

    def build_table(self):
        """
        Konfiguruje strukturę tabeli:
         - wyłącza edycję i zaznaczanie,
         - ustawia liczbę kolumn i ich nagłówki,
         - resetuje wiersze.
        """
        
        # Wyłączenie interakcji użytkownika z tabelą
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)
        self.horizontalHeader().setSectionsClickable(False)
        self.horizontalHeader().setHighlightSections(False)

        # Liczba kolumn: 1 na numer rzutu + po jednej na każdego gracza
        num_players = 2 if self.two_players else 1
        self.setColumnCount(1 + num_players)

        # Ustawienie nagłówków
        headers = ["Nr rzutu"] + [f"Gracz {i+1}" for i in range(num_players)]
        self.setHorizontalHeaderLabels(headers)

        # Ukrycie nagłówków wierszy
        self.verticalHeader().setVisible(False)

        #kolumna 0 (nr rzutu) - dopasowanie szerokość do zawartości
        header = self.horizontalHeader()
        header.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)

        # Pozostałe kolumny: równomiernie rozciągane
        for indeks_kolumny in range(1, 1+num_players):
            header.setSectionResizeMode(indeks_kolumny, QHeaderView.ResizeMode.Stretch)

        # Reset wierszy
        self.setRowCount(0)

    def add_shot(self, state: dict):
        """
        Dodaje nowy wpis do tabeli na podstawie słownika z sygnału wysłanego przez tarczę.


        Sygnał jest postaci słownika z kluczami:
            - 'throw_number_game': int (numer bieżącego rzutu w całej grze)
            - 'current_player': int (indeks aktywnego gracza (0 lub 1)),
            - 'last_shots_player_i': str (wynik ostatniego rzutu gracza i)
        """
        # Pobranie wartości z przekazanego stanu, obsługa nieprawidłowych wartości
        throw_number_global = state.get('throw_number_game', 0)
        if throw_number_global <= 0:
            return

        current_player = state.get('current_player', 0)

        last_shot = state.get(f'last_shots_player_{current_player + 1}', '')
        if last_shot is None:
            last_shot = "Miss"

        row = throw_number_global - 1
        # Jeśli to nowy wiersz, dodaje go i ustawia numer
        if row >= self.rowCount():
            self.insertRow(row)
            self.setItem(row, 0, QTableWidgetItem(str(row + 1)))

        # Wypełnienie komórki wynikiem rzutu
        column = 1 + current_player
        item = QTableWidgetItem(last_shot if last_shot else "Miss")
        item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
        self.setItem(row, column, item)

        # Przewinięcie widoku na dół, by ostatni wiersz był widoczny
        self.scrollToBottom()

    # Funkcje do zapisu i wczytania danych
    def get_state(self):
        data = []
        for row in range(self.rowCount()):
            row_data = []
            for col in range(self.columnCount()):
                item = self.item(row, col)
                row_data.append(item.text() if item else "")
            data.append(row_data)
        return data

    def load_state(self, data):
        self.setRowCount(0)
        for row_data in data:
            row_index = self.rowCount()
            self.insertRow(row_index)
            for col_index, value in enumerate(row_data):
                item = QTableWidgetItem(value)
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.setItem(row_index, col_index, item)
        self.scrollToBottom()
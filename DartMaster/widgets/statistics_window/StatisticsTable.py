from PyQt6.QtWidgets import QTableWidgetItem, QAbstractItemView, QHeaderView, QTableWidget
from PyQt6.QtCore import Qt

class StatisticsTable(QTableWidget):
    def __init__(self, show_p1: bool = True, show_p2: bool = False):
        super().__init__()
        self.setFocusPolicy(Qt.FocusPolicy.StrongFocus)
        self.setObjectName("StatisticsTable")
        self.show_p1 = show_p1
        self.show_p2 = show_p2
        self.create_table()
        self.state()

    def set_show_p1(self, show: bool) -> None:
        """
        Funkcja zmieniająca wyświetlaną tabelę zależnie od checkboxa czy gracz1, czy gracz2
        """
        self.show_p1 = show
        # Sprawdzenie czy tabelka jest w trakcie gry, czy podsumowania
        if self.columnCount() == 8:
            # Pokazanie wszystkich wierszy aktualnego gracza oraz ukrycie czekającego
            for i in range(self.rowCount()):
                if self.show_p1 != bool(int(self.item(i, 7).text())):
                    self.setRowHidden(i, False)
                else:
                    self.setRowHidden(i, True)

    def set_show_p2(self, show: bool) -> None:
        """
        Funkcja potrzebna do maina
        """
        self.show_p2 = show

    def create_table(self) -> None:
        """
        Funkcja tworząca template tabeli wyświetlanej w trakcie meczu
        """
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

        self.clearContents()
        self.setColumnCount(8)
        self.setColumnHidden(7, True)
        self.setRowCount(0)
        self.verticalHeader().setVisible(False)
        self.setHorizontalHeaderLabels(["Runda", "Rzut", "Typ pola", "Punkty", "Średnia pkt rundy", "Checkout", "Bust"])

        # Estetyka nagłówków
        hh = self.horizontalHeader()
        hh.setStretchLastSection(False)
        for i in range(7):
            hh.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        hh.setSectionsClickable(False)
        hh.setHighlightSections(False)

    def create_data(self, which_player: int) -> list:
        """
        Funkcja tworząca listę list zawierającą wszystkie dane z gry
        """
        rounds = []
        throws = []
        target_types = []
        pts = []
        avg_r_pts = []
        checkout = []
        bust = []
        player_num = []
        for row in range(self.rowCount()):
            if int(self.item(row, 7).text()) == which_player:
                rounds.append(int(self.item(row, 0).text()))
                throw = int(self.item(row, 1).text())
                throws.append(throw)
                target_types.append(self.item(row, 2).text())
                pts.append(int(self.item(row, 3).text()))
                avg = self.item(row, 4).text()
                if avg == '-':
                    avg_r_pts.append('-')
                else:
                    avg_r_pts.append(float(avg))
                checkout.append(self.item(row, 5).text())
                bust.append(self.item(row, 6).text())
                player_num.append(int(self.item(row, 7).text()))
        avg_r_pts[0] = "-"

        return [rounds, throws, target_types, pts, avg_r_pts, checkout, bust, player_num]

    def reset_table(self) -> None:
        """
        Funkcja resetująca tabelkę
        """
        self.clear()
        self.create_table()

    def create_summary(self, num_players: int, who_won: int = 0) -> None:
        """
        Funkcja tworząca tabelkę z podsumowaniem korzystając z listy list danych zależnie od ilości graczy
        """
        # Pobranie informacji o grze gracza 1 - występuje zawsze
        data = self.create_data(0)
        # Pobranie informacji o grze gracza 2 - jeżeli taki był
        if num_players == 2:
            data2 = self.create_data(1)

        self.clearContents()
        self.setColumnCount(num_players)
        self.setRowCount(10)
        for row in range(self.rowCount()):
            self.setRowHidden(row, False)
        self.verticalHeader().setVisible(True)
        self.horizontalHeader().setVisible(True)
        self.setVerticalHeaderLabels(["Średnia punktów w meczu", "Średnia punktów w pełnej rundzie", "Ilość podwójnych",
                                      "Ilość potrójnych","Ilość outer bull", "Ilość bullseye",
                                      "Skuteczność checkout'ów", "Ilość prób checkout'ów", "Ilość rund",
                                      "Ilość bust'ów"])

        # Estetyka nagłówków kolumn zależnie od ilości graczy
        self.setHorizontalHeaderLabels(['Gracz1'])
        if num_players == 2:
            self.setHorizontalHeaderLabels(['Gracz1', 'Gracz2'])

        hh = self.horizontalHeader()
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.ResizeToContents)
        for i in range(1, num_players):
            hh.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        hh.setSectionsClickable(False)
        hh.setHighlightSections(False)

        # Estetyka nagłówków wierszy
        vh = self.verticalHeader()
        for i in range(10):
            vh.setSectionResizeMode(i, QHeaderView.ResizeMode.Stretch)
        vh.setSectionsClickable(False)
        vh.setHighlightSections(False)

        # Wypełnienie tabeli informacjami o graczu 1 - zachodzi zawsze
        self.setItem(0, 0, QTableWidgetItem(str(round(sum(data[3]) / len(data[3]), 2))))
        averages = [x for x in data[4] if x != '-']
        self.setItem(1, 0, QTableWidgetItem(str(round(sum(averages) / len(averages), 2))))
        self.setItem(2, 0, QTableWidgetItem(str(data[2].count('double'))))
        self.setItem(3, 0, QTableWidgetItem(str(data[2].count('triple'))))
        self.setItem(4, 0, QTableWidgetItem(str(data[2].count('outer bull'))))
        self.setItem(5, 0, QTableWidgetItem(str(data[2].count('bullseye'))))
        if who_won == 0:
            value = 1 / (data[5].count('nieudany') + ("udany" in data[5]))
            percent = round(value * 100, 2)
            self.setItem(6, 0, QTableWidgetItem(f"{percent}%"))
        else:
            self.setItem(6, 0, QTableWidgetItem('0%'))
        self.setItem(7, 0, QTableWidgetItem(str(data[5].count('nieudany') + ("udany" in data[5]))))
        self.setItem(8, 0, QTableWidgetItem(str(len(data[0]))))
        self.setItem(9, 0, QTableWidgetItem(str(data[6].count('tak'))))

        # Wypełnienie tabeli informacjami o graczu 2 - jeżeli taki istniał
        if num_players == 2:
            self.setItem(0, 1, QTableWidgetItem(str(round(sum(data2[3]) / len(data2[3]), 2))))
            averages = [x for x in data2[4] if x != '-']
            self.setItem(1, 1, QTableWidgetItem(str(round(sum(averages) / len(averages), 2))))
            self.setItem(2, 1, QTableWidgetItem(str(data2[2].count('double'))))
            self.setItem(3, 1, QTableWidgetItem(str(data2[2].count('triple'))))
            self.setItem(4, 1, QTableWidgetItem(str(data2[2].count('outer bull'))))
            self.setItem(5, 1, QTableWidgetItem(str(data2[2].count('bullseye'))))
            if who_won == 1:
                self.setItem(6, 1,
                             QTableWidgetItem(str(round(1 / (data2[5].count('nieudany') + ("udany" in data2[5])), 2))))
            else: self.setItem(6, 1, QTableWidgetItem('0'))
            self.setItem(7, 1, QTableWidgetItem(str(data2[5].count('nieudany') + ("udany" in data2[5]))))
            self.setItem(8, 1, QTableWidgetItem(str(len(data2[0]))))
            self.setItem(9, 1, QTableWidgetItem(str(data2[6].count('tak'))))

    def add_row(self, row_position: int, c_round: int, throw: int, target_type: str, pts: int, key: str, left: int,
                current_player: int) -> None:
        """
        Funkcja dodająca nowy wiersz zawierający informacje o najnowszym rzucie
        """
        self.insertRow(row_position)
        self.setItem(row_position, 0, QTableWidgetItem(str(c_round)))
        self.setItem(row_position, 1, QTableWidgetItem(str(throw)))
        self.setItem(row_position, 2, QTableWidgetItem(str(target_type)))
        self.setItem(row_position, 3, QTableWidgetItem(str(pts)))
        if int(self.item(row_position, 1).text()) % 3 == 0:
            if row_position == 0 or row_position == 1:
                self.setItem(row_position, 4, QTableWidgetItem('-'))
            else:
                self.setItem(row_position, 4,
                             QTableWidgetItem(str(round((int(self.item(row_position - 2, 3).text())
                                                                    + int(self.item(row_position - 1, 3).text())
                                                                    + int(self.item(row_position, 3).text())) / 3,
                                                                    2))))
        else:
            self.setItem(row_position, 4, QTableWidgetItem("-"))
        if row_position != 0:
            if key == 'Bust':
                self.setItem(row_position, 5, QTableWidgetItem('nieudany'))
                self.setItem(row_position, 6, QTableWidgetItem('tak'))
            else:
                self.setItem(row_position, 6, QTableWidgetItem('-'))
                potentials = list(range(2, 41, 2)) + [50]
                if left + pts in potentials:
                    if pts == 0 and (target_type == 'double' or target_type == 'bull'):
                        self.setItem(row_position, 5, QTableWidgetItem('udany'))
                    else:
                        self.setItem(row_position, 5, QTableWidgetItem('nieudany'))
                else:
                    self.setItem(row_position, 5, QTableWidgetItem('-'))
        else:
            self.setItem(row_position, 5, QTableWidgetItem('-'))
            self.setItem(row_position, 6, QTableWidgetItem('-'))
        self.setItem(row_position, 7, QTableWidgetItem(f"{current_player}"))
        self.scrollToBottom()

    def decode_throw(self, code: str) -> tuple:
        """
        Funkcja która rozszyfrowuje rzut na odpowiednie pole oraz punty uzyskane z rzutu
        """
        if code == '':
            return 0, 0
        if code == 'Miss':
            target_type = 'miss'
            pts = 0
        elif code == 'Bust':
            target_type = '-'
            pts = 0
        elif code == 'Outer Bull':
            target_type = 'outer bull'
            pts = 25
        elif code == 'Bull':
            target_type = 'bullseye'
            pts = 50
        elif code[0] == 'D':
            target_type = 'double'
            pts = 2 * int(code[1:])
        elif code[0] == 'T':
            target_type = 'triple'
            pts = 3 * int(code[1:])
        else:
            target_type = 'normal'
            pts = int(code)

        return target_type, pts

    def is_2_player_match(self) -> int:
        """
        Funkcja sprawdzająca ilość graczy w meczu
        """
        for row in range(self.rowCount()):
            if self.item(row, 7).text() == "1":
                return 1
        return 0

    def on_game_update(self, state: dict) -> None:
        """
        Funkcja która aktualizuję całą zawartość tabeli przy nowym sygnale - rzucie
        """
        # Sprawdzenie czy gra się zakończyła
        game_state = state.get('game_active')

        # Pobranie punktów pozostałych dla obu graczy
        pts_left = [state.get('points_left_player_1', 0), state.get('points_left_player_2', 0)]

        # Jeśli tabela jest w trybie podsumowania (kolumn <= 2), resetujemy ją
        if self.columnCount() <= 2:
            self.reset_table()
            return
        
        # Jeśli gra się zakończyła, tworzymy podsumowanie
        if not game_state:
            if self.is_2_player_match() == 1:
                who_won = pts_left[1] == 0
                self.create_summary(2)
            else:
                self.create_summary(1)
            return

        # Pobranie danych z sygnału
        current_player = state.get('current_player', 0)
        pts_left = [
            state.get('points_left_player_1', 0),
            state.get('points_left_player_2', 0) ]
        key = [
            state.get('last_shots_player_1'),
            state.get('last_shots_player_2') ]
        
        # Dekodowanie rzutu do typu pola i zdobytych punktów
        target_type, pts_earned = self.decode_throw(key[current_player])
        if (target_type, pts_earned) == (0, 0):
            return

        # Przygotowanie parametrów nowego wiersza
        row_position = self.rowCount()
        c_round = state.get('throw_series_number', 0)
        throw = [
            state.get('throw_number_player_1', 0),
            state.get('throw_number_player_2', 0)
        ]

        # Dodanie nowego wiersza z danymi rzutu
        self.add_row(
            row_position,
            c_round,
            throw[current_player],
            target_type,
            pts_earned,
            key[current_player],
            pts_left[current_player],
            current_player
        )

        # Określenie widoczności wiersza w zależności od zaznaczonego gracza
        should_be_visible = (
            (current_player == 0 and self.show_p1) or
            (current_player == 1 and self.show_p2)
        )
        self.setRowHidden(row_position, not should_be_visible)
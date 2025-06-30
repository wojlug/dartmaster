from PyQt6.QtWidgets import (QLabel, QWidget, QVBoxLayout)
from PyQt6.QtCore import Qt

class GameInfoWidget(QWidget):
    """
    Widget wyświetlający informacje o stanie gry.
    W trybie dwóch graczy informuje który gracz wykonuje ruch, pozostałą liczbę rzutów oraz numer serii.
    Po zakończeniu gry wyświetla komunikat o zwycięzcy.
    """
    def __init__(self, two_players: bool = False):
        super().__init__()
        self.two_players=two_players
        self.setObjectName('GameInfoWidget')

        self.info_label = QLabel(self)
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        # Zezwolenie na stylowanie tła widgetu przez QSS
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        layout = QVBoxLayout(self)
        layout.addWidget(self.info_label)
        # Wyzerowanie marginesów, aby wypełniać cały obszar
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        # Inicjalizacja tekstu przy starcie gry
        self.on_start()

    def set_num_players(self, two_players: bool):
        """
        Zmiana trybu gry na jedno- lub dwuosobowy.
        Jeśli wartość nie ulega zmianie, nic się nie dzieje.
        Po zmianie trybu odświeżany jest tekst początkowy.
        """
        if two_players == self.two_players:
            # Brak zmiany trybu gry, pominięcie odświeżenia
            return
    
        self.two_players = two_players
        self.info_label.clear()         # usunięcie poprzedniego tekstu
        self.on_start()
    
    def on_start(self):
        """
        Wyświetlenie tekstu na początku gry.
        Rzuty zawsze zaczynają się od serii 1 i 3 rzutów.
        """
        if self.two_players:
            # Tryb dwóch graczy: informacja o początku tury Gracza 1
            self.info_label.setText(f"Gracz 1 rzuca.\nPozostało rzutów: 3. Seria nr: 1.")
        else:
            # Tryb jednoosobowy: tylko liczba rzutów i seria
            self.info_label.setText(f"Pozostało rzutów: 3. Seria nr: 1.")

    def on_game_update(self, state: dict):
        """
        Aktualizacja etykiety na podstawie przekazanego słownika stanu gry.
        Sprawdza zwycięzcę, liczbę rzutów i zmienia informację o aktualnym graczu oraz numer serii.
        Słownik stanu gry zawiera klucze:
            - 'current_player': int (0 lub 1)
            - 'throw_series_number': int (numer bieżącej serii)
            - 'points_left_player_i': int (punkty pozostałe dla gracza i)
            - 'throws_left': int (liczba pozostałych rzutów w serii)
        """
        # Pobranie wartości ze stanu, ustawienie domyślnych wartości 
        current_player = state.get('current_player', 0)
        series = state.get('throw_series_number', 0)
        pts_player1 = state.get('points_left_player_1')
        pts_player2 = state.get('points_left_player_2')
        throws_left = state.get('throws_left', 0)

        # Sprawdzenie warunku zwycięstwa: pozostałe punkty do zdobycia == 0
        if pts_player1 == 0:
            self.info_label.setText("<b><span style='color:yellow;'>Gracz 1 wygrywa!</span></b>")
            return
        
        if pts_player2 == 0:
            self.info_label.setText("<b><span style='color:yellow;'>Gracz 2 wygrywa!</span></b>")
            return

        # Jeśli gracz wyczerpał swoje rzuty następuje przejście do nastepniej serii (i gracza, jeśli taki istnieje)
        if throws_left == 0:
            # W trybie dwuosobowym zmiana gracza: 0->1 lub 1->0
            if self.two_players:
                next_player = 1 - current_player
                player_text = f"Rzuca Gracz {next_player + 1}.\n"
            else:
                player_text = ''
            throws_text = "Pozostało rzutów: 3"
            series = series + 1
        else:
            # W trakcie serii: informacja o rzucającym i pozostałych rzutach
            player_text = f"Rzuca Gracz {current_player + 1}.\n" if self.two_players else ""
            throws_text = f"Pozostało rzutów: {throws_left}"

        # Konstrukcja końcowego tekstu do wyświetlenia i aktualizacja etykiety
        text = f"{player_text} {throws_text}. Seria nr: {series}."
        self.info_label.setText(text)
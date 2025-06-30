from PyQt6.QtWidgets import QWidget, QVBoxLayout, QSizePolicy
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator, MultipleLocator
from PyQt6.QtCore    import Qt

class GameProgressionPlot(QWidget):
    """
    Widżet wyświetlający wykres przebiegu gry w darta.
    Pokazuje spadek punktów dla każdego rzutu obu graczy z lokalnym numerem rzutu.
    """
    def __init__(self, two_players: bool = False, parent=None) -> None:
        super().__init__(parent)
        self.two_players = two_players

        self.canvas = FigureCanvas(Figure(figsize=(5, 3)))
        self.ax = self.canvas.figure.add_subplot(111)
        self.canvas.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)

        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.canvas)

        # Inicjalizacja danych i liczników
        self.reset_plot()


    def set_num_players(self, two_players: bool) -> None:
        """
        Zmienia liczbę graczy i resetuje dane oraz wykres.
        """
        self.two_players = two_players
        self.reset_plot()
        self.draw_chart()

    def reset_plot(self) -> None:
        """
        Resetuje wykres do stanu początkowego
        """
        # Gracz 1
        self.throws_p1 = [0]
        self.points_p1 = [501]
        self.counter_p1 = 1
        # Gracz 2
        self.throws_p2 = [0]
        self.points_p2 = [501]
        self.counter_p2 = 1

        # Ustawienie osi
        self.ax.clear()
        self.ax.set_xlim(0, 20)
        self.ax.set_ylim(0, 520)
        self.ax.set_xlabel('Numer rzutu (lokalny)', fontname='Segoe UI', fontsize=12, fontweight='light', labelpad=10)
        self.ax.set_ylabel('Pozostałe punkty', fontname='Segoe UI', fontsize=12, fontweight='light', labelpad=10)
        self.ax.xaxis.set_major_locator(MultipleLocator(3))
        self.ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        self.ax.set_yticks(range(0, 521, 50))
        self.ax.grid(True, linestyle='-', linewidth=0.8, alpha=0.5)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)

        # Punkt startowy
        self.ax.plot([0], [501], marker='o', color='gray', markersize=6)

        # Dopasowanie wielkości
        self.canvas.figure.tight_layout()
        self.canvas.draw()


    def on_game_update(self, state: dict) -> None:
        """
        Aktualizuje dane i rysuje wykres.
        'last_shot_by_player': 0 lub 1,
        'points_left_player_1' i 'points_left_player_2'.
        Numer rzutu lokalny: p1 od 0, p2 od 1.
        """
        player = state.get('last_shot_by_player')
        if player == 0:
            pts1 = state.get('points_left_player_1')
            if pts1 is not None:
                idx = self.counter_p1
                self.throws_p1.append(idx)
                self.points_p1.append(pts1)
                self.counter_p1 += 1
        elif player == 1 and self.two_players:
            pts2 = state.get('points_left_player_2')
            if pts2 is not None:
                idx = self.counter_p2
                self.throws_p2.append(idx)
                self.points_p2.append(pts2)
                self.counter_p2 += 1
        self.draw_chart()

    def draw_chart(self) -> None:
        """
        Rysuje wykres, ustawia skalowanie osi
        """
        self.ax.clear()
        # Ustal zakres osi X
        max_throw = max(self.counter_p1, self.counter_p2) if self.two_players else self.counter_p1
        self.ax.set_xlim(0, max(max_throw, 2) + 1)
        # Zakres osi Y
        self.ax.set_ylim(0, 520)

        # Ustawienia osi i siatki
        self.ax.set_xlabel('Numer rzutu', fontname='Segoe UI', fontsize=12, fontweight='light', labelpad=10)
        self.ax.set_ylabel('Pozostałe punkty', fontname='Segoe UI', fontsize=12, fontweight='light', labelpad=10)
        self.ax.xaxis.set_major_locator(MultipleLocator(3))
        self.ax.yaxis.set_major_locator(MaxNLocator(integer=True))
        self.ax.set_yticks(range(0, 521, 50))
        self.ax.grid(True, linestyle='-', linewidth=0.8, alpha=0.5)
        self.ax.spines['top'].set_visible(False)
        self.ax.spines['right'].set_visible(False)

        # Rysowanie serii
        if self.throws_p1:
            self.ax.plot(
                self.throws_p1,
                self.points_p1,
                marker='o', linestyle='--', linewidth=2, markersize=6, label='Gracz 1')
        if self.two_players and self.throws_p2:
            self.ax.plot(
                self.throws_p2,
                self.points_p2,
                marker='s', linestyle='--', linewidth=2, markersize=6, label='Gracz 2')

        # Legenda
        legend = self.ax.legend(frameon=True, edgecolor='gray', fontsize=10)
        legend.get_frame().set_alpha(0.9)

        self.canvas.figure.tight_layout()
        self.canvas.draw()

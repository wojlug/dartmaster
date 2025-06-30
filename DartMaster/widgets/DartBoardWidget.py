import sys
import os
import math
import json
from PyQt6.QtWidgets import QWidget, QApplication, QFileDialog, QMessageBox, QTableWidgetItem
from PyQt6.QtGui import QPainter, QBrush, QPen, QColor, QFont, QPixmap, QFontMetrics
from PyQt6.QtCore import Qt, QPoint, QRect, pyqtSignal
from functools import lru_cache


BASE_DIR = sys.path[0]
dart_image1_path = os.path.join(BASE_DIR, "assets", "dart.png")
dart_image2_path = os.path.join(BASE_DIR, "assets", "dart2.png")



#  ---------------------------------------------------------
#  -                 <<<STRATEGIA>>>                       -
#  - Program na bieżąco oblicza optymalną strategię trzech -
#  - kolejnych rzutów, które pomogą nam jak najszybciej    -
#  -                zakończyć rozgrywkę                    -
#  ---------------------------------------------------------

def generate_optimal_checkouts():
    singles = [(f'S{i}', i) for i in range(1, 21)] + [('S25', 25)]
    doubles = [(f'D{i}', i * 2) for i in range(1, 21)] + [('D25', 50)]
    triples = [(f'T{i}', i * 3) for i in range(1, 21)]
    all_throws = singles + doubles + triples

    #sortowanie od najwyższych wartości do najniższych
    all_throws.sort(key=lambda x: (-x[1], x[0][0] != 'T', x[0][0] != 'D'))

    @lru_cache(maxsize=512)
    def find_checkout(points):
        if points <= 1:
            return None

        # spr zamkniecia w 1 rzucie
        for name, value in doubles:
            if value == points:
                return [name]

        # spr zamkniecia w 2 rzutach
        for a_name, a_value in all_throws:
            if a_value >= points:
                continue
            remaining = points - a_value
            if remaining <= 1:
                continue
            for b_name, b_value in doubles:
                if b_value == remaining:
                    return [a_name, b_name]

        # spr zamkniecia w 3 rzutach
        for a_name, a_value in all_throws:
            if a_value >= points:
                continue
            for b_name, b_value in all_throws:
                if a_value + b_value >= points:
                    continue
                remaining = points - a_value - b_value
                if remaining <= 1:
                    continue
                for c_name, c_value in doubles:
                    if c_value == remaining:
                        return [a_name, b_name, c_name]

        return None

    optimal_checkouts = {}
    for points in range(2, 171):
        checkout = find_checkout(points)
        if checkout:
            converted = []
            for throw in checkout:
                if throw.startswith('S'):
                    num = throw[1:]
                    if num == '25':
                        converted.append('25')
                    else:
                        converted.append(num)
                elif throw.startswith('D'):
                    num = throw[1:]
                    if num == '25':
                        converted.append('BULL')
                    else:
                        converted.append(f'D{num}')
                elif throw.startswith('T'):
                    num = throw[1:]
                    converted.append(f'T{num}')
            optimal_checkouts[points] = converted

    return optimal_checkouts


def generate_setup_route(score: int) -> list[str]:
    """Generuje setupy dla prostych zamknięć (20,16,8,...)"""
    setup = []
    remaining = score

    # wysokie triple
    high_value_targets = ['T20', 'T19', 'T18', 'T17', 'T16']

    # szybkie schodzenie
    for target in high_value_targets:
        val = int(target[1:]) * 3
        while remaining - val >= 100:  # zejscie ponizej 170
            setup.append(target)
            remaining -= val
            if len(setup) == 3:
                return setup

    # zejscie do łatwego zamknięcia
    if remaining > 170:
        for target in high_value_targets:
            val = int(target[1:]) * 3
            if remaining - val == 170:
                setup.append(target)
                remaining -= val
                break

    # optymalny chceckout
    if remaining <= 170:
        checkout_route = generate_checkout_route(remaining)
        if checkout_route:
            setup.extend(checkout_route[:3 - len(setup)])
        else:
            # gdy nie da się zamknąć, zejdź do parzytsej liczby
            while len(setup) < 3 and remaining > 0:
                if remaining % 2 == 0 and (remaining // 2) <= 20:
                    setup.append(f'D{remaining // 2}')
                    remaining = 0
                else:
                    # zejście pojedynczymi
                    setup.append('1')
                    remaining -= 1

    return setup[:3]  # max 3 rzuty

def convert_to_strategy(route: list[str]) -> list[str]:
    """Poprawna konwersja notacji PDC na format widgetu"""
    converted = []
    for item in route:
        if item == 'BULL':
            converted.append('A25')  # bull
        elif item == '25':
            converted.append('B25')  # outer bull
        elif item.startswith('T'):
            val = int(item[1:])
            if val <= 20:
                converted.append(f"D{val}")
        elif item.startswith('D'):
            val = int(item[1:])
            if val <= 20:
                converted.append(f"F{val}")
        else:
            val = int(item)
            if val <= 20:
                converted.append(f"E{val}")
    return converted



def generate_checkout_route(points: int) -> list[str]:
    """Generuje optymalną ścieżkę zamknięcia dla podanej liczby punktów."""
    checkouts = generate_optimal_checkouts()
    return checkouts.get(points, [])

# ======= Definicja widgetu tarczy do darta =========
class TarczaWidget(QWidget):
    # Sygnał emitowany przy zmianie stanu gry (np. ruch gracza)
    state_changed = pyqtSignal(dict)

    def __init__(self, two_players=False, show_strategy=False, main_window=None):
        super().__init__()
        self.setMinimumSize(500, 500)
        self.num_sectors = 20
        self.main_window = main_window
        # Kolejność numerów na tarczy (zaczynając od 6 w górze)
        self.dart_order = [6, 13, 4, 18, 1, 20, 5, 12, 9, 14,
                           11, 8, 16, 7, 19, 3, 17, 2, 15, 10]
        # Mapowanie numeru sektora na kąt (używane do pozycji strzałów)
        self.sector_order = {
            6: -1, 13: -2, 4: -3, 18: -4, 1: -5, 20: -6,
            5: -7, 12: -8, 9: -9, 14: -10, 11: -11, 8: -12,
            16: -13, 7: -14, 19: -15, 3: -16, 17: -17,
            2: -18, 15: -19, 10: 0
        }
        self.dart_positions = []  # Lista pozycji trafień gracza
        self.best_sector = None
        center = QPoint(self.width() // 2, self.height() // 2)
        radius = min(self.width() - 80, self.height() - 80) // 2
        self.last_center = center
        self.last_radius = radius
        # Ładujemy obrazki lotek (sprawdzenie, czy wczytanie przebiegło poprawnie)
        self.orig_image = QPixmap(dart_image1_path)
        self.orig_image_2 = QPixmap(dart_image2_path)
        #print("Obrazek załadowany:", not self.image.isNull())
        #print("Obrazek załadowany:", not self.image_2.isNull()

        # Tryb gry: jeden lub dwóch graczy
        self.single_player = not two_players
        self.two_players = two_players
        self.show_strategy = show_strategy
        self.reset_game(two_players)

    def reset_game(self, two_players=False):
        """
        Resetuje stan gry do wartości początkowych:
        - punkty startowe,
        - liczba rzutów,
        - zmienne pomocnicze do śledzenia ruchów.
        """
        self.two_players = two_players
        self.single_player = not two_players
        self.points = [501, 501]
        self.throws_left = 3
        self.current_player = 0
        self.last_shots = ["", ""]
        self.last_shot_by_player = 0
        self.throw_number_game = 0
        self.throw_number_player = [0, 0]
        self.throw_series_number = 1
        self.dart_positions = []
        self.game_active = True
        self.player_1 = True

        # Initialize strategies for both players
        setup_1 = convert_to_strategy(generate_setup_route(self.points[0]))
        setup_2 = convert_to_strategy(generate_setup_route(self.points[1]))
        self.strategy = setup_1.copy()
        self.full_strategy = setup_1
        self.strategy_2 = setup_2.copy()
        self.full_strategy_2 = setup_2

        self.emit_state()
        self.update()

    def save_game(self):
        filename, _ = QFileDialog.getSaveFileName(self, "Zapisz grę", "saved_games", "Pliki JSON (*.json)")
        if not filename:
            return

        game_data = {
            "single_player": self.single_player,
            "points": self.points,
            "throws_left": self.throws_left,
            "current_player": self.current_player,
            "last_shots": self.last_shots,
            "throw_number_game": self.throw_number_game,
            "throw_number_player": self.throw_number_player,
            "throw_series_number": self.throw_series_number,
            "game_active": self.game_active,
        }

        if self.main_window:
            game_data["throw_table_data"] = self.main_window.throw_table.get_state()
            # game_data["statistics_table_data"] = self.main_window.stats_dialog.stats_table.get_state()
            game_data["wykres_data"] = {
                "throws_p1": self.main_window.stats_dialog.game_plot.throws_p1,
                "points_p1": self.main_window.stats_dialog.game_plot.points_p1,
                "throws_p2": getattr(self.main_window.stats_dialog.game_plot, "throws_p2", []),
                "points_p2": getattr(self.main_window.stats_dialog.game_plot, "points_p2", []),
                "counter_p1": self.main_window.stats_dialog.game_plot.counter_p1,
                "counter_p2": self.main_window.stats_dialog.game_plot.counter_p2,
            }

        try:
            with open(filename, "w") as f:
                json.dump(game_data, f)
            QMessageBox.information(self, "Zapisano", f"Gra została zapisana do:\n{filename}")
        except Exception as e:
            QMessageBox.warning(self, "Błąd zapisu", f"Nie udało się zapisać gry:\n{e}")


# Wczytywanie stanu gry i liczby graczy
    def load_game(self):
        filename, _ = QFileDialog.getOpenFileName(self, "Wczytaj grę", "saved_games", "Pliki JSON (*.json)")
        if not filename:
            return

        try:
            with open(filename, "r") as f:
                game_data = json.load(f)

            if self.main_window:
                expected_two_players = not game_data.get("single_player", True)
                cb = self.main_window.ui.checkBox_Player2
                cb.blockSignals(True)
                cb.setChecked(expected_two_players)
                cb.blockSignals(False)
                self.main_window.change_player_count(expected_two_players)

            self.single_player = game_data.get("single_player", True)
            self.points = game_data["points"]
            self.throws_left = game_data["throws_left"]
            self.current_player = game_data["current_player"]
            self.last_shots = game_data["last_shots"]
            self.throw_number_game = game_data["throw_number_game"]
            self.throw_number_player = game_data["throw_number_player"]
            self.throw_series_number = game_data["throw_series_number"]
            self.game_active = game_data["game_active"]

            if self.main_window:
                # Przywracanie tabeli
                data = game_data.get("stats_table_data")
                if data:
                    self.main_window.stats_dialog.stats_table.setRowCount(0)
                    for row in zip(*data):
                        row_position = self.main_window.stats_dialog.stats_table.rowCount()
                        self.main_window.stats_dialog.stats_table.insertRow(row_position)
                        for col, val in enumerate(row):
                            self.main_window.stats_dialog.stats_table.setItem(row_position, col, QTableWidgetItem(str(val)))

                # Przywracanie wykresu
                # self.main_window.stats_dialog.reset_plot()
                wykres_data = game_data.get("wykres_data")
                if wykres_data:
                    wykres = self.main_window.stats_dialog.game_plot
                    wykres.throws_p1 = wykres_data["throws_p1"]
                    wykres.points_p1 = wykres_data["points_p1"]
                    wykres.counter_p1 = wykres_data["counter_p1"]

                    if not self.single_player:
                        wykres.throws_p2 = wykres_data["throws_p2"]
                        wykres.points_p2 = wykres_data["points_p2"]
                        wykres.counter_p2 = wykres_data["counter_p2"]

                    else:
                        wykres.counter_p2 = 0

                    wykres.draw_chart()

                # Wczytanie danych do ThrowTable
                throw_data = game_data.get("throw_table_data")
                if throw_data:
                    self.main_window.throw_table.load_state(throw_data)

                # # Wczytanie danych do StatisticsTable
                if "statistics_table_data" in game_data:
                    self.main_window.stats_dialog.stats_table.load_state(game_data["statistics_table_data"])

            self.update()

            QMessageBox.information(self, "Wczytano", f"Pomyślnie wczytano grę z:\n{filename}")
        except Exception as e:
            QMessageBox.warning(self, "Błąd wczytywania", f"Nie udało się wczytać gry:\n{e}")

    def paintEvent(self, event):
        """
        Funkcja odpowiedzialna za renderowanie tarczy, strategii oraz rzutów na ekranie.
        Wywoływana automatycznie przy odświeżeniu widgetu lub zmianie jego stanu.

        Argumenty:
        event -- zdarzenie typu QPaintEvent przekazywane przez Qt
        """
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        # Wyznaczamy środek i maksymalny promień tarczy
        #80 jest arbitralna wartość dobrana tak, by:
        #1.zmieścić numerki sektorów poza tarczą,
        #2.zostawić ramkę (obwódkę zewnętrzną),
        #3.uniknąć przycinania grafiki w oknie.
        center = QPoint(self.width() // 2, self.height() // 2)
        max_radius = min(self.width() - 80, self.height() - 80) // 2
        cx, cy = center.x(), center.y()

        # Ustalamy proporcje poszczególnych pierścieni tarczy
        bull_radius = int(max_radius * 0.03448)
        outer_bull_radius = int(max_radius * 0.10345)
        triple_inner_radius = int(max_radius * 0.58621)
        triple_outer_radius = int(max_radius * 0.65517)
        double_inner_radius = int(max_radius * 0.93103)
        double_outer_radius = int(max_radius * 1)

        # obudowa zewnętrzna
        painter.setBrush(QBrush(QColor(15, 17, 19)))
        painter.drawEllipse(center, max_radius + 40, max_radius + 40)


        # Wyjaśnienie: PyQt nie posiada osobnej funkcji do rysowania łuków bezpośrednio na okręgu.
        # Zamiast tego używa prostokąta (QRect), w który wpisana jest elipsa lub jej wycinek (łuk).
        # QRect(x, y, w, h):
        #   x, y – współrzędne lewego górnego rogu prostokąta,
        #   w, h – szerokość i wysokość prostokąta.
        # drawPie(...) rysuje wypełniony wycinek elipsy (plaster tortu) wewnątrz podanego prostokąta,
        # zaczynając od kąta start_angle i rozciągając się o zakres span_angle.
        # W PyQt kąt podawany jest w szesnastych części stopnia (1° = 16 jednostek).
        # Dodatkowo: w systemie współrzędnych PyQt:
        #   - Kąt 0° wskazuje poziomo w prawo (oś X rosnąca),
        #   - Kąty rosną w kierunku przeciwnym do ruchu wskazówek zegara,
        #   - Dlatego podając kąty ujemne, obracamy zgodnie z ruchem wskazówek zegara,
        #     co pozwala poprawnie rozmieścić sektory tarczy jak w prawdziwej grze w darta.

        #==================================================================================
                                    # Konstruowanie Tarczy
        #==================================================================================

        # ===== Konstrukcja sektorów: pętlą po 20 kawałkach (plasterki tortu) =====
        # Dodajemy offset 9° do każdego start_angle, by obrócić tarczę tak, że sektor '6' jest pionowo u góry
        for j in range(self.num_sectors + 1):
            i = j % self.num_sectors # wprowadzamy kolejny jeszcze jedno rysowanie pod koniec konstrukcji tarczy, tak aby kontury były poprawne,
            #ale zeby nie tworzyć dodatkowego sektora, dzielimy z resztą
            start_angle = j * 360 / self.num_sectors + 9
            span_angle = 360 / self.num_sectors
            is_even = (i % 2 == 0)

            # Obliczenie kąta w radianach do pozycji numerków sektorów
            angle_rad = math.radians(-start_angle - span_angle / 2)
            label_radius = max_radius + 20
            label_x = cx + int(label_radius * math.cos(angle_rad))
            label_y = cy + int(label_radius * math.sin(angle_rad))

            # Ustalenie kolorów dla pojedynczego, potrojonego i podwojonego pola
            single_color = QColor(255, 255, 255) if is_even else QColor(45, 47, 49)
            triple_color = QColor(109, 176, 109) if is_even else QColor(240, 86, 86)
            double_color = QColor(70, 135, 70) if is_even else QColor(207, 64, 64)

            # Rysowanie pola podwojonego (na zewnątrz)
            painter.setBrush(QBrush(double_color))
            painter.drawPie(
                QRect(cx - double_outer_radius, cy - double_outer_radius,
                      double_outer_radius * 2, double_outer_radius * 2),
                int(-start_angle * 16), int(-span_angle * 16)
            )

            # Rysowanie pola pojedynczego (między podwojonym a potrojonym)
            painter.setBrush(QBrush(single_color))
            painter.drawPie(
                QRect(cx - double_inner_radius, cy - double_inner_radius,
                      double_inner_radius * 2, double_inner_radius * 2),
                int(-start_angle * 16), int(-span_angle * 16)
            )

            # Rysowanie pola potrojonego
            painter.setBrush(QBrush(triple_color))
            painter.drawPie(
                QRect(cx - triple_outer_radius, cy - triple_outer_radius,
                      triple_outer_radius * 2, triple_outer_radius * 2),
                int(-start_angle * 16), int(-span_angle * 16)
            )

            # Rysowanie wewnętrznego pola pojedynczego (wewnątrz potrojenia)
            painter.setBrush(QBrush(single_color))
            painter.setPen(QPen(Qt.GlobalColor.black, 1))
            painter.drawPie(
                QRect(cx - triple_inner_radius, cy - triple_inner_radius,
                      triple_inner_radius * 2, triple_inner_radius * 2),
                int(-start_angle * 16), int(-span_angle * 16)
            )

            # ===== Dodawanie etykiet z numerami sektorów =====
            text = str(self.dart_order[(i + 1) % 20])
            font = QFont("Arial", 15)
            font.setBold(True)
            painter.setFont(font)
            # Pomiar wymiarów tekstu
            metrics = QFontMetrics(font)
            text_width = metrics.horizontalAdvance(text)
            text_height = metrics.height()
            # Obliczenie współrzędnych rysowania tak, aby punkt (label_x, label_y) był środkiem tekstu
            painter.setPen(QColor(255, 255, 255))
            painter.drawText(
                int(label_x - text_width / 2),
                int(label_y + text_height / 2 - metrics.descent()),
                text
            )
            painter.setPen(Qt.GlobalColor.black)

        # ===== Rysowanie bull (środek tarczy) =====
        painter.setBrush(QBrush(QColor(109, 176, 109)))
        painter.setPen(QPen(Qt.GlobalColor.black, 1))
        painter.drawEllipse(center, outer_bull_radius, outer_bull_radius)

        painter.setBrush(QBrush(QColor(240, 86, 86)))
        painter.drawEllipse(center, bull_radius, bull_radius)

        #==================================================================================
                                    # STRATEGIA (rysowanie)
        #==================================================================================

        # Wybieramy strategię i odpowiadające kolory w zależności od gracza
        if self.single_player or (self.two_players and self.current_player == 0):
            strategy = self.strategy
            colors_draw = [QColor("#2E75B6"), QColor("#5B9BD5"), QColor("#AEDFF7")]
        elif self.two_players and self.current_player == 1:
            strategy = self.strategy_2
            colors_draw = [QColor("#D4711F"), QColor("#F79F4A"), QColor("#F7C59F")]
        strategy = strategy[::-1]
        colors_draw = colors_draw[::-1]
        if self.show_strategy:
            bulls_to_draw = [] # przechowuje informacje o bull/outer_bull do późniejszego rysowania

            # rysowanie wszystkiego oprócz bulli
            for i, position in enumerate(strategy):
                if position == 'A25':
                    bulls_to_draw.append((i, 'bull'))
                    continue
                elif position == 'B25':
                    bulls_to_draw.append((i, 'outer_bull'))
                    continue
            # iteracja po elementach strategii
            for i, position in enumerate(strategy):
                try:
                    sector = int(position[1:])  # numer sektora
                    if sector not in self.sector_order:
                        continue  # pomiń nieistniejące sektory np. 35
                    ring_code = position[0]
                    angle_index = self.sector_order[sector]
                except (ValueError, KeyError):
                    continue  # pomiń błędne dane

                start_angle = angle_index * 360 / self.num_sectors + 9
                color_brush = QBrush(colors_draw[i])  # kolor strategii dla tego rzutu
                is_even = self.sector_order[sector] % 2 == 0
                single_color = QColor(255, 255, 255) if is_even else QColor(45, 47, 49)
                triple_color = QColor(109, 176, 109) if is_even else QColor(240, 86, 86)
                double_color = QColor(70, 135, 70) if is_even else QColor(207, 64, 64)

                # określamy które pierścienie mają być kolorowane
                cond_bull = (ring_code == 'A')
                cond_outer_bull = (ring_code == 'B')
                cond_inner_triple = (ring_code == 'C')
                cond_outer_triple = (ring_code == 'D')
                cond_inner_single = (ring_code == 'E')
                cond_outer_double = (ring_code == 'F')
                # Bull traktujemy osobno: zapisujemy do listy, rysowanie odroczone
                if cond_bull:
                    bulls_to_draw.append((i, 'bull'))
                    continue
                elif cond_outer_bull:
                    bulls_to_draw.append((i, 'outer_bull'))
                    continue
                else:
                    # podwójny pierścień
                    painter.setBrush(cond_outer_double and color_brush or QBrush(double_color))
                    painter.drawPie(
                        QRect(center.x() - double_outer_radius,
                              center.y() - double_outer_radius,
                              double_outer_radius * 2, double_outer_radius * 2),
                        int(-start_angle * 16), int(-span_angle * 16)
                    )
                    # pojedynczy wewnętrzny
                    painter.setBrush(cond_inner_single and color_brush or QBrush(single_color))
                    painter.drawPie(
                        QRect(center.x() - double_inner_radius,
                              center.y() - double_inner_radius,
                              double_inner_radius * 2, double_inner_radius * 2),
                        int(-start_angle * 16), int(-span_angle * 16)
                    )
                    # potrójny zewnętrzny
                    painter.setBrush(cond_outer_triple and color_brush or QBrush(triple_color))
                    painter.drawPie(
                        QRect(center.x() - triple_outer_radius,
                              center.y() - triple_outer_radius,
                              triple_outer_radius * 2, triple_outer_radius * 2),
                        int(-start_angle * 16), int(-span_angle * 16)
                    )
                    # potrójny wewnętrzny
                    painter.setBrush(cond_inner_triple and color_brush or QBrush(single_color))
                    painter.drawPie(
                        QRect(center.x() - triple_inner_radius,
                              center.y() - triple_inner_radius,
                              triple_inner_radius * 2, triple_inner_radius * 2),
                        int(-start_angle * 16), int(-span_angle * 16)
                    )
                    # outer bull
                    painter.setBrush(QBrush(QColor(109, 176, 109)))
                    painter.drawEllipse(center, outer_bull_radius, outer_bull_radius)

                    # bull
                    painter.setBrush(QBrush(QColor(240, 86, 86)))
                    painter.drawEllipse(center, bull_radius, bull_radius)

            #rysujemy po odzielnych pętalch tak aby nigdy bull nie został nadpisany przez outer bull
            for i, type in bulls_to_draw:
                if type == 'outer_bull':
                    painter.setBrush(QBrush(colors_draw[i]))
                    painter.drawEllipse(center, outer_bull_radius, outer_bull_radius)

                    painter.setBrush(QBrush(QColor(240, 86, 86)))  # przywróć bull wewnętrzny
                    painter.drawEllipse(center, bull_radius, bull_radius)

            for i, type in bulls_to_draw:
                if type == 'bull':
                    painter.setBrush(QBrush(colors_draw[i]))
                    painter.drawEllipse(center, bull_radius, bull_radius)

        # ==================================================================================
        # Tworzenie Rzutek
        # ==================================================================================
        # jako że lewy górny róg obrazka znajdzie się w miejscy kliknięcia, musimy odjąć połowe szerokosci obrazka od współrzędnej x, w
        # ten sposób uzyskamy obrazek któreko strzałka ozwierciedla punkt w kóry klikneliśmy
        # przygotuj skalowane obrazki
        arrow_size = max(1, int(max_radius * 0.15))
        img1 = self.orig_image.scaled(arrow_size, arrow_size,
                                      Qt.AspectRatioMode.KeepAspectRatio,
                                      Qt.TransformationMode.SmoothTransformation)
        img2 = self.orig_image_2.scaled(arrow_size, arrow_size,
                                        Qt.AspectRatioMode.KeepAspectRatio,
                                        Qt.TransformationMode.SmoothTransformation)

        for pid, angle, r_norm in self.dart_positions:
            # oblicz pozycję
            x = cx + math.cos(angle) * (r_norm * max_radius)
            y = cy + math.sin(angle) * (r_norm * max_radius)
            pix = img1 if (pid == 1 or self.single_player) else img2
            painter.drawPixmap(int(x - pix.width() / 2),
                               int(y),
                               pix)

    #==================================================================================
                               # Obsługa kliknięcia myszą
    #==================================================================================

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.update()

    def mousePressEvent(self, event):
        """
        Funkcja obsługująca kliknięcie myszą na tarczy do gry w darta.
        Rejestruje pozycję rzutu, oblicza sektor i pierścień trafienia,
        aktualizuje stan gry, punktację oraz realizuje logikę strategii.

        Argumenty:
        event -- zdarzenie typu QMouseEvent przekazywane przez Qt
        """
        # środek i maks. promień aktualnej tarczy
        cx, cy = self.width() // 2, self.height() // 2
        max_radius = min(self.width() - 80, self.height() - 80) / 2
        # kliknięcie
        x = event.position().x()
        y = event.position().y()
        dx = x - cx
        dy = y - cy
        # kąt (-π..π) i normowana odległość
        angle = math.atan2(dy, dx)
        r = math.hypot(dx, dy)
        r_norm = r / max_radius

        pid = 1 if self.current_player == 0 else 2
        # zapisujemy (pid, angle, r_norm)
        self.dart_positions.append((pid, angle, r_norm))
        if len(self.dart_positions) > 6:
            self.dart_positions.pop(0) #usuwamy szóstą rzutkę tak aby zwiekszyć czytelnosć na ekranie
        # Przeliczenie współrzędnych względem środka tarczy
        pos = event.position()
        x, y = pos.x(), pos.y()
        cx, cy = self.width() // 2, self.height() // 2
        dx, dy = x - cx, cy - y
        r = math.hypot(dx, dy)
        max_radius = min(self.width() - 80, self.height() - 80) // 2
        r_norm = r / max_radius
        # Rzut poza tarczę
        if r > max_radius:
            self.last_shots[self.current_player] = "Miss"
            self.last_shot_by_player = self.current_player
            self.throw_number_game += 1
            self.throw_number_player[self.current_player] += 1
            self.throws_left -= 1
            self.emit_state()
            if self.throws_left == 0:
                self.end_turn()
            self.update()
            return

        # Obliczamy kąt od osi X w stopniach, przekształcamy na układ tarczy:
        # atan2(-dy, dx) bo y jest odwrócone, wynik w [-180,180], +360 i %360 -> [0,360)
        angle = (math.degrees(math.atan2(-dy, dx)) + 360) % 360
        # Odejmujemy 9° (offset tarczy), aby sektor 6 był pionowo w górze,
        # a następnie znów bierzemy moduł 360
        adjusted_angle = (angle - 9 + 360) % 360
        sector = int(adjusted_angle // (360 / self.num_sectors))
        Dict = {"bull": 'A', "outer bull": 'B', "single ring (inner)": 'E',
                "triple ring": 'D', "single ring (outer)": 'E', "double ring": 'F'}
        # dart_order_extended powtarza kolejność liczb, przesunięcie o 1 do indeksowania
        dart_order_extended = [6, 10, 15, 2, 17, 3, 19, 7, 16, 8,
                               11, 14, 9, 12, 5, 20, 1, 18, 4, 13, 6, 10]
        sector_value = dart_order_extended[sector + 1]
        # Wybór pierścienia na podstawie znormalizowanego promienia
        if r_norm <= 0.03448:
            ring = "bull"
        elif r_norm <= 0.10345:
            ring = "outer bull"
        elif r_norm <= 0.58621:
            ring = "single ring (inner)"
        elif r_norm <= 0.65517:
            ring = "triple ring"
        elif r_norm <= 0.93103:
            ring = "single ring (outer)"
        elif r_norm <= 1:
            ring = "double ring"
        else:
            ring = "miss"

        expected = str(Dict[ring] + str(dart_order_extended[sector + 1]))
        # Porównujemy złożony kod rzutu z oczekiwanym z listy i usuwamy po trafieniu
        current_player = self.current_player
        if current_player == 0 and self.strategy:
            if expected == self.strategy[0]:
                self.strategy.pop(0)
        elif current_player == 1 and self.strategy_2:
            if expected == self.strategy_2[0]:
                self.strategy_2.pop(0)
        # Aktualizujemy punktację i odświeżamy widok
        self.points_scored(sector_value, ring)
        self.update()

    def points_scored(self, sector, ring):
        if not self.game_active:
            return

        multiplier = 1
        if ring == "bull":
            score = 50
            shot_str = "Bull"
        elif ring == "outer bull":
            score = 25
            shot_str = "Outer Bull"
        elif ring == "double ring":
            multiplier = 2
            score = sector * multiplier
            shot_str = f"D{sector}"
        elif ring == "triple ring":
            multiplier = 3
            score = sector * multiplier
            shot_str = f"T{sector}"
        else:
            score = sector
            shot_str = str(sector)

        current = self.current_player
        new_total = self.points[current] - score

        #warunki sprawdzające busta
        if new_total < 0 or new_total == 1 or (new_total == 0 and ring not in ["double ring", "bull"]):
            self.last_shots[current] = "Bust"
            self.throw_number_game += 1
            self.throw_number_player[current] += 1
            self.throws_left = 0
            self.emit_state()
            self.end_turn()
            return

        #update strategii po rzucie
        if new_total <= 170:
            route = generate_checkout_route(new_total)
            if not route:  # jeśli nie da się zamknąć gry w pozostałych rzutach, znajduje miejsce na tarczy, w które strzelić, aby mieć później łatwe zamknięcie
                route = generate_setup_route(new_total)
        else:
            route = generate_setup_route(new_total)

        converted = convert_to_strategy(route)

        if current == 0:
            self.strategy = converted.copy()
            self.full_strategy = converted
        else:
            self.strategy_2 = converted.copy()
            self.full_strategy_2 = converted

        self.points[current] = new_total
        self.last_shots[current] = shot_str
        self.last_shot_by_player = current
        self.throw_number_game += 1
        self.throw_number_player[current] += 1
        self.throws_left -= 1
        self.emit_state()

        #sprawdzanie wygranej
        if self.points[current] == 0:
            self.game_active = False
            self.emit_state()
            return

        #zmiana kolejki
        if self.throws_left == 0:
            self.end_turn()

    def end_turn(self):
        self.throws_left = 3
        self.throw_series_number += 1
        self.throw_number_player[self.current_player] = 0
        if not self.single_player:
            self.current_player = 1 - self.current_player
            # Update strategy display for new player
            self.update()

    #sygnał z informacjami niezbędnymu do funkcjonowania tabelek
    def emit_state(self):
        self.state_changed.emit({
            "last_shots_player_1": self.last_shots[0],
            "last_shots_player_2": self.last_shots[1],
            "last_shot_by_player": self.last_shot_by_player,
            "current_player": self.current_player,
            "throw_number_game": self.throw_number_game,
            "throw_number_player_1": self.throw_number_player[0],
            "throw_number_player_2": self.throw_number_player[1],
            "throw_series_number": self.throw_series_number,
            "points_left_player_1": self.points[0],
            "points_left_player_2": self.points[1],
            "throws_left": self.throws_left,
            "game_active": self.game_active,
            "optimal_sector": self.strategy if self.current_player == 0 else self.strategy_2,
            "full_strategy_0": self.full_strategy,
            "full_strategy_1": self.full_strategy_2
        })


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = TarczaWidget()
    window.setWindowTitle("Tarcza do darta z podświetlaną strategią")
    window.show()
    sys.exit(app.exec())
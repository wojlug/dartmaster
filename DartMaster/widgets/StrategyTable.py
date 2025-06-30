from PyQt6.QtWidgets import ( QTableWidget, QTableWidgetItem, QHeaderView, QAbstractItemView,
                             QStyledItemDelegate, QStyleOptionViewItem, QStyle, QFrame )
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QPainter, QBrush, QColor


class StrategyTable(QTableWidget):
    """
    Tabela strategii rzutów.
    Zarządza liczbą graczy, aktualizacją zawartości oraz kolorem hover nad komórkami.
    """
    def __init__(self, two_players=False):
        super().__init__()
        self.two_players = two_players
        self.current_player = 0
        self.setObjectName('StrategyTable')
        
        # Umożliwienie stosowanie stylów QSS w tle widgetu, ustawienie ramki
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
        self.setFrameShadow(QFrame.Shadow.Raised)

        # Włączenie śledzenia ruchu myszy wewnątrz tabeli i jej viewportu
        self.setMouseTracking(True)
        self.viewport().setMouseTracking(True)

        # Początkowy delegat rysujący hover (domyślnie gracz 0)
        delegate = RowHoverDelegate(0, self)
        self.setItemDelegate(delegate)

        # Zbudowanie tabeli, wypełnienie jej domyślnymi wartościami i ukrycie
        self.build_table()
        self.on_start()
        self.hide()

    def set_num_players(self, two_players: bool):
        """
        Ustawia tryb jedno- lub dwuosobowy.
        """
        self.two_players = two_players

    def reset_table(self):
        """
        Czyści zawartość i przywraca stan początkowy tabeli, a następnie ukrywa ją.
        """
        self.clearContents()
        self.on_start()
        self.hide()

    def build_table(self):
        """
        Konfiguruje kolumny, wiersze, nagłówki.
        Wyłącza edycję, wybór i przewijanie oraz dostosowuje rozmiary sekcji.
        """
        # Ustawienie wymiarów tabeli
        self.setColumnCount(2)
        self.setRowCount(3)

        # Ustawienie nagłówków poziomych, ukrycie scrollbara
        self.setHorizontalHeaderLabels(['Rzut', 'Optymalny obszar'])
        self.verticalScrollBar().hide()
        self.horizontalScrollBar().hide()

        # Wyłączenie interakcji użytkownika z tabelą
        self.setFocusPolicy(Qt.FocusPolicy.NoFocus)
        self.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.setSelectionMode(QAbstractItemView.SelectionMode.NoSelection)

        # # Konfiguracja poziomego nagłówka (kolumn)
        hh = self.horizontalHeader()
        hh.setSectionResizeMode(0, QHeaderView.ResizeMode.ResizeToContents)
        hh.setSectionResizeMode(1, QHeaderView.ResizeMode.Stretch)
        hh.setSectionsClickable(False)
        hh.setHighlightSections(False)

        # # Konfiguracja pionowego nagłówka (wierszy)
        vh = self.verticalHeader()
        vh.setVisible(False)
        vh.setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        vh.setSectionsClickable(False)
        vh.setHighlightSections(False)

    def on_start(self):
        """
        Wstawia do tabeli domyślne wartości:
        numery rzutów w kolumnie 0 oraz znaki '-' w kolumnie 1.
        Ustawia delegata dla gracza 1 i ukrywa tabelę.
        """
        self.clearContents()
        for i in range(3):
            # Komórka z numerem rzutu (kolumna 0):
            num_item = QTableWidgetItem(str(i+1))
            num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.setItem(i, 0, num_item)

            # Komórka z obszarem (kolumna 1):
            throw_item = QTableWidgetItem('-')
            throw_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.setItem(i, 1, throw_item)
        
        # Delegat rysujący hover dla gracza 1 (jego indeks to 0)
        self.setItemDelegate(RowHoverDelegate(0, self))

        # Ukrycie tabeli na starcie
        self.hide()

    def add_strategy(self, state: dict):
        """
        Aktualizuje tabelę strategii, pokazując strategię następnego gracza przy zmianie tury
        i zaznacza które sektory zostały już trafione
        """
        try:
            optimal_list = state.get('optimal_sector', [])
            current_player = state.get('current_player', 0)
            throws_left = state.get('throws_left', 0)
            game_active = state.get('game_active', True)
            last_shot = state.get(f'last_shots_player_{current_player + 1}', '')

            # Aktualizacja aktualnego gracza
            self.current_player = current_player

            # Zmiania gracza w przypadku skończenia tury rzutów
            if throws_left == 0:
                if self.two_players:
                    next_player = 1 - current_player
                    self.current_player = next_player

            self.setItemDelegate(RowHoverDelegate(self.current_player, self))

            # Nie czyścimy całej tabeli, tylko aktualizujemy zawartość
            self.setRowCount(3)  # Zawsze 3 wiersze


            # Specjalna obsługa zmiany gracza w trybie dwuosobowym
            if self.two_players and throws_left == 0:
                next_player = 1 - current_player
                next_player_strategy = state.get(f'full_strategy_{next_player}', [])
                optimal_list = next_player_strategy[:3]
            elif throws_left > 0:
                optimal_list = optimal_list[:3]  # Zawsze pokazujemy 3 rzuty

            # Wypełnianie tabeli
            for i in range(3):
                # Numer rzutu
                num_item = QTableWidgetItem(str(i + 1))
                num_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.setItem(i, 0, num_item)

                # Obszar do trafienia
                if i < len(optimal_list):
                    throw = optimal_list[i]
                    throw_text = self.convert_throw_code(throw)

                    # Sprawdzamy czy ten rzut został właśnie trafiony
                    is_hit = (last_shot == throw_text or
                              last_shot == throw_text.replace('D', '') or
                              last_shot == throw_text.replace('T', ''))

                    throw_item = QTableWidgetItem(throw_text)
                    throw_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)

                    # Zaznaczamy trafiony sektor
                    if is_hit:
                        throw_item.setBackground(QColor(100, 255, 100))
                        throw_item.setData(Qt.ItemDataRole.UserRole, True)
                    else:
                        throw_item.setBackground(QColor(255, 255, 255))
                        throw_item.setData(Qt.ItemDataRole.UserRole, False)

                    self.setItem(i, 1, throw_item)
                else:
                    # Puste miejsce jeśli nie ma strategii
                    throw_item = QTableWidgetItem('-')
                    throw_item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.setItem(i, 1, throw_item)

            self.viewport().update()

        except Exception as e:
            print(f"Błąd aktualizacji strategii: {str(e)}")
            self.hide()

    def toggle_table(self):
        """
        Przełącza widoczność tabeli (ukrywa/pokazuje).
        """
        visible = not self.isVisible()
        self.setVisible(visible)

    def convert_throw_code(self, code: str) -> str:
        """
        Konwertuje kod obszaru (np. 'D20', 'A25') na czytelną nazwę.
        """
        if not code:
            return ""

        prefix = code[0]
        sector = code[1:]

        if prefix == 'A':
            return "Bullseye (50)"
        elif prefix == 'B':
            return "Outer Bull (25)"
        elif prefix == 'D':
            return f"Triple {sector}"
        elif prefix == 'F':
            return f"Double {sector}"
        elif prefix == 'E':
            return f"Single {sector}"
        else:
            return code


class RowHoverDelegate(QStyledItemDelegate):
    """
    Delegat do malowania komórek QTableWidget z podświetleniem
    odpowiednim kolorem w zależności od gracza i wiersza.
    """
    def __init__(self, player: int=0, parent=None):
        super().__init__(parent)

        # Definicja palet kolorów hover dla dwóch trybów graczy
        self.hover_colors = {
            0: {0: QColor("#2E75B6"), 1: QColor("#5B9BD5"), 2: QColor("#AEDFF7")},  # gracz 1 (indeks 0)
            1: {0: QColor("#D4711F"), 1: QColor("#F79F4A"), 2: QColor("#F7C59F")},  # gracz 2 (indeks 1)
        }[player]


    def paint(self, painter: QPainter, option: QStyleOptionViewItem, index):
        # Jeśli mysz jest nad komórką, wypełnia tło kolorem hover
        if option.state & QStyle.StateFlag.State_MouseOver:
            color = self.hover_colors.get(index.row(), QColor("white"))
            painter.save()
            painter.fillRect(option.rect, QBrush(color))
            painter.restore()

         # Rysowanie tekstu z wyśrodkowaniem i czarną ramką
        painter.save()
        painter.setPen(QColor("black"))
        painter.drawText(option.rect, Qt.AlignmentFlag.AlignCenter, index.data())
        painter.restore()

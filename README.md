# DartMaster, 2025

Desktop darts application (Python, PyQt6): interactive dartboard, game logic for 1-2 players (bust and double-out rules), real-time optimal checkout suggestions (up to 3 throws), statistics and a game progression plot. Group project (5 people).

Aplikacja do wizualizacji gry w darty.

Autorzy/Authors:
Kacper Fuczek,
Wojciech Ługowski,
Bartosz Golubiewski,
Jakub Woźniak,
Kamil Soszyński

--- 
## Run

```
pip install PyQt6 matplotlib
python DartMaster/DartMaster.py
```

---

## Rozkład pracy:

* design UI oraz ustawienie wszystkiego w Designerze - B. Golubiewski
* plik .qss oraz stylizacja aplikacji - B. Golubiewski

Widżety:

* DartBoardWidget i logika gry - K. Fuczek, W. Ługowski
* GameInfoWidget, NewGameMessageBox, ScoreBoard, ThrowTable - B. Golubiewski
* StrategyTable - W. Ługowski
* GameProgressionPlot, zapisywanie i wczytywanie pliku - J. Woźniak
* StatisticsTable - K. Soszyński

Animacje: B. Golubiewski

Grafika:
* rzutki - Kacper Fuczek
* logo aplikacji, ikonka aplikacji - ChatGPT


# Nachrechnung zu Shetty et al. (2026) und Villarrubia et al. (2026)

Rechnet aus den veröffentlichten Schätzungen von Shetty et al. den mittleren absoluten Fehler (MAE) nach und vergleicht ihn mit der Median-Baseline. Die Median-Baseline gibt jedem Testticket den Median der Story Points der Trainingstickets seines Projekts. Ein weiteres Skript prüft bei Villarrubia et al., wie stark deren Ergebnis in Stunden von der Zuordnung T-Shirt-Größe → Stunden abhängt.

## Daten

Replikationspaket von Shetty et al.: github.com/hil-se/LLM_Story_Point, MIT-Lizenz, Stand 01.10.2026 (Commit 37e73fa). Es enthält den Datensatz von Choetkiertikul et al. mit der Aufteilung in Trainings- und Testtickets (`data/test/`) und die Schätzungen je Ticket (`results/`).

```
git clone https://github.com/hil-se/LLM_Story_Point.git
cd LLM_Story_Point
git checkout 37e73fa
python3 -I <pfad-zu-diesem-ordner>/shetty_nachrechnung_signifikanz.py
```

Die Skripte zu Shetty et al. werden im Ordner des Replikationspakets aufgerufen, weil sie dessen Dateien mit relativen Pfaden lesen. Sie brauchen `numpy` und `scipy`. Die Kommentare in den Skripten nennen noch die Pfade im Arbeitsrepository der Autoren: `kontaminationstest/daten/shetty-repo/` für das Replikationspaket und `privat/skripte/` für die Skripte selbst. Gemeint sind das geklonte Replikationspaket und dieser Ordner.

Villarrubia et al.: veröffentlichte Daten auf Zenodo, https://doi.org/10.5281/zenodo.20260923 (CC BY 4.0), Datei `dataset-large_language_models_for_agile_effort_estimation.xls`. Das Skript braucht zusätzlich `xlrd` und bekommt den Pfad zur Datei als Argument:

```
python3 -I villarrubia_zuordnung.py <pfad-zur-xls-datei>
```

## Skripte

| Skript | Was es rechnet | Wo in der Arbeit |
|---|---|---|
| `shetty_nachrechnung_mae.py` | MAE je LLM und Projekt ohne Beispiele, gegen Median- und Mittelwert-Baseline | 3.1 |
| `shetty_nachrechnung_signifikanz.py` | MAE ohne und mit Beispielen (Auswahl nach Häufigkeit „Count“ und über die Skala „Scale“), Wilcoxon-Test für gepaarte Werte je Projekt, zweiseitig, Holm-Korrektur über die Projekte | 3.1, 3.2, Tabelle 2 |
| `shetty_anteil_358.py` | Anteil der Schätzungen 3, 5 oder 8 bei den LLMs und beim Team | 3.1 |
| `shetty_streuung.py` | Spearman-Korrelation zwischen dem Vorsprung des LLM vor der Median-Baseline und der Streuung der Story Points über die Projekte | 3.1 |
| `shetty_streuung_abbildung.py` | Koordinaten für Abbildung 1 | Abbildung 1 |
| `trainierte_modelle_gegen_median.py` | Median-Baseline auf den Testtickets, verglichen mit den veröffentlichten Werten trainierter Modelle (Khan et al. 2025, Tab. 3; Tawosi et al. 2024, Tab. II; Repository von Khan et al., Commit b7790ad). Die Werte aus den Papern stehen im Skript | 3.1 |
| `shetty_haeufigkeit_gegen_skala.py` | Beispiele nach Häufigkeit direkt gegen Beispiele über die Skala, auf denselben Testtickets: Wilcoxon-Test je Projekt mit Holm-Korrektur und über die MAE der 16 Projekte | 3.2, Tabelle 6 |
| `shetty_anteil_zu_hoch.py` | Anteil der Testtickets, bei denen ein LLM über den Story Points des Teams liegt, ohne und mit Beispielen | 4.1 |
| `villarrubia_zuordnung.py` | Fehler der LLMs und der Entwickler in Stunden bei verschiedenen Zuordnungen T-Shirt-Größe → Stunden (Daten von Villarrubia et al.) | 4.1 |

`shetty_streuung.py`, `shetty_streuung_abbildung.py` und `shetty_anteil_358.py` laden `shetty_nachrechnung_signifikanz.py` aus demselben Ordner.

## Ausgaben

`ausgaben/` enthält die Ausgabe jedes Skripts, vom 27.11.2026 bzw. für die letzten drei Skripte der Tabelle vom 16.12.2026. Für Kimi K2 fehlt in `results/RQ1_ZeroShot_Direct/kimi/jirasoftware_kimi_ZeroShot.csv` die Markierung der Testtickets, deshalb rechnen die Skripte Kimi K2 mit 15 Projekten. Bei DeepSeek V3.2 fehlen für 3 Testtickets Vorhersagen.

# V&V Stufe 4, Teile B und C: Befund

Branch `stufe-4-mandelmanager`, Pull Request #19, Referenzstand Implementierung `ddb121fcb7f950586e87cf17b30e4e58c94c5ac7`, Dokumentationsstand `974f13c`. Stand: 05.12.2026.

## Gesamteindruck

Die Umsetzung folgt dem Ablagekonzept sauber, aber Teil C würde ich so noch nicht abnehmen. Es gibt einen echten Fehler, eine Entscheidung für die Projektleitung und einige Testlücken.

**Umfang:** Rein statische Durchsicht, nichts ausgeführt (Windows, SMB und Python 3.14 standen nicht zur Verfügung). Gelesen: `ergebnisse`, `warteschlange`, `arbeiter`, `server`, `jobs`, `kommandozeile`, `ablage`, `typen`, `test_stufe4_ablage.py`, der Implementierungsnachweis, beide Specs und alle Diffs der geänderten Alttests.

## Was ich bestätigen kann

- **Programmstand:** Die vier Folgecommits nach `ddb121f` (`21ac795`, `1050502`, `526600b`, `974f13c`) ändern nur den Nachweis. Der getestete Code ist unverändert.
- **Zahlen:** 842 + 19 = 861. Die Korrekturtabelle zählt genau 19 Einträge. `test_stufe4_ablage.py` enthält 14 Tests, passend zu den „12 abgewählten“ Fällen im SMB-T4-Lauf.
- **Alttests:** Die 19 Korrekturen entsprechen der Begründungstabelle. `test_abbruch_nach_veroeffentlichung` ist stärker geworden, weil jede Neuberechnung jetzt `pytest.fail` auslöst. Drei Verhaltenswechsel sind aufgefallen: Der Rest-Aufräumtest prüft nichts mehr auf Löschung (siehe Befund 1), das zweite „entdeckt“ im Protokoll entfällt, und `test_ergebnis_ohne_bild` erwartet jetzt 409 statt 200/404.

## Befunde

### 1. Entscheidung für die Projektleitung: Abbruch beim Schreiben erzwingt Handarbeit

`schreibe_lauf` schreibt `lauf.json` zuletzt, und `lies_temporaer` verlangt `lauf.json`, `bild.png` und `stufen.npy`. Jeder Abbruch oder Stromausfall während des Schreibens (bei großen Rastern Sekunden bis Minuten) hinterlässt deshalb ein `.teil`, das als „nicht eindeutig zuordenbar“ gilt. Der Arbeiter hält dann an. Der Test `test_t3_unbekannter_temporärer_rest` verlangt genau dieses Verhalten.

Die Spec sagt in §5, `Name.teil` sei dem einzigen Arbeiter vorbehalten, und die Tabelle nennt „eigenen temporären Rest bereinigen“. Der Arbeiter ist jetzt per Mutex einzigartig.

**Vorschlag:** Ein `.teil` zum Job in `laeuft` wird bereinigt, wenn es nur bekannte Dateinamen, nur reguläre Dateien und keine Unterordner enthält. Alles andere bleibt Halt. Das ist eine Interpretation der Spec und daher eine Entscheidung der Projektleitung.

### 2. Fehler: Endlosschleife bei dauerhaftem Veröffentlichungsfehler

In `bearbeite` fängt `except OSError` jeden Fehler beim Veröffentlichen und ruft `_wiederanlauf` auf. Der löscht das fertige, passende `.teil` per `rmtree` und stellt den Job nach `neu` zurück. Es gibt keinen Zähler, und der Job ist sofort wieder dran. Bei einer dauerhaften Ursache rechnet der Arbeiter endlos neu und verwirft jedes Mal ein fertiges Ergebnis. Dauerhafte Ursachen sind zum Beispiel eine fehlende Berechtigung auf dem Serienordner oder ein Pfad über 260 Zeichen.

Bei einer kurzzeitigen Ursache, etwa einem Virenscanner mit offenem Handle im `.teil`, wird komplett neu gerechnet statt kurz zu wiederholen.

**Vorschlag:** Den Rename 2–3-mal mit kurzer Pause wiederholen, danach kontrollierter Halt mit erhaltenem `.teil`.

### 3. Fehler: Der Windows-Wächter wirkt nicht

`JobAblagefehler` ist eine Unterklasse von `OSError`. Der Wächter „Ergebnisveröffentlichung erfordert Windows“ liegt im selben `try` und wird vom `except OSError` verschluckt. Auf Windows ist das folgenlos, auf Linux oder Mac läuft dieselbe Schleife wie in Befund 2.

**Abhilfe:** Ein `except JobAblagefehler: raise` vor dem `except OSError`.

### 4. Fremddatei im Serienordner macht die ganze Serie unsichtbar

`erfasse` klassifiziert einen Ordner nur dann als Serie, wenn er ausschließlich Unterordner enthält. Eine einzige Fremddatei lässt ihn als Konflikt gelten, etwa `.DS_Store` vom Mac-Finder auf SMB, `desktop.ini` oder ein NAS-Indexordner wie `@eaDir`, falls das NAS so etwas anlegt. Folgen:

- Die Bilder der Serie verschwinden aus der Galerie und lösen mit 404 auf.
- Neue Jobs der Serie bekommen 409.
- Bereits eingereihte Jobs der Serie landen fälschlich in `fehler`.

**Vorschlag:** Bekannte OS-Metadateien ignorieren und in `pruefe` nur als Hinweis ausgeben.

### 5. Kleiner Fehler: Namensprüfung

`ablage.pruefe_name` sperrt nur `/\:*?"<>|`. Steuerzeichen und NUL fehlen. Windows lehnt sie erst beim Umbenennen ab, und die API antwortet mit 500 statt 400. Bei NUL ist es eine ungefangene `ValueError`.

## Testlücken gegenüber Ablagekonzept §8

- **T1/T8:** Kein Test für Links und Junctions. Der Code in `_modus` ist vorhanden, aber ungeprüft. `mklink /J` geht ohne Adminrechte.
- **T2:** Es fehlen „gleiche Job-ID in zwei Serien“, unlesbare Ordner und die Namensprüfung bei Jobübergängen.
- **T3:** Es fehlt der Fall „fremdes oder defektes Endziel → Job nach `fehler`, Ergebnis unverändert“.
- **T5:** Der Rennen-Test prüft nur Statuscodes. „Genau eine Mutation“ sollte am Dateiort belegt werden.
- **T6:** Der Kollisionszweig beim Archivnamen wird nur zufällig getroffen, je nachdem ob beide Aufrufe in derselben Sekunde liegen. Mit eingefrorener Uhr (`protokoll.jetzt` patchen) wird er deterministisch.
- **T7:** Der Test belegt nicht, dass der abgewiesene zweite Prozess Lebenszeichen und Protokoll unangetastet lässt. Im Code stimmt es.
- **T8/R35.5:** Die Überschneidung ist nur auf dem Anlagepfad getestet. Freigabe und Arbeiteraufnahme habe ich nicht gesehen (die Alttests kenne ich nur als Diff).
- **Befunde 2 und 4** haben jeweils keinen Test.

## Prozess und Dokumentation

- **4-A offen:** Spec §10 verlangt 4-B bis 4-H erst nach P1, und 4-A ist laut Nachweis noch offen. Es gibt keine dokumentierte Entscheidung, 4-B/4-C vorzuziehen. Ein Satz dazu im Nachweis genügt.
- **PR #19:** Titel und Beschreibung sagen noch „Spezifikationsentwurf, keine Implementierung“. Die Specs tragen den Status „Freigabe ausstehend“. Beim Merge wäre der Stand widersprüchlich.
- **Version:** Sie bleibt 0.3.0, obwohl neue API-Endpunkte dazugekommen sind. Eine laufende Instanz ist dadurch nicht von Stufe 3 unterscheidbar.
- **Kopf des Nachweises:** Er verweist auf „den Commit dieses Dokuments“, das ändert sich mit jedem Doku-Commit. Besser steht dort `ddb121f` als getesteter Stand.
- **Sicherheit (Spec §9, noch nicht umgesetzt):** `/freigeben` und `/verwerfen` funktionieren als bodylose POSTs und sind damit einfache Cross-Site-Anfragen. Die Origin-/Host-Prüfung gehört vor die Auslieferung der Web-App (4-D).

### Für 4-D vormerken

- Die Vorschau dekodiert bei jeder Anfrage das ganze Bild (10.000² RGB sind ca. 300 MB) und hat weder Cache noch Parallelitätsgrenze.
- Die Schwelle steht nicht in der Listenantwort, obwohl R30.2 sie verlangt.
- Der Joblink `ergebnis` erscheint nur im Stand `fertig`.

## Nächster Schritt

Für die Befunde 1–5 und die Testlücken pytest-Fälle und Korrekturvorschläge als Auftrag für Claude Code formulieren. Zuvor ist die Entscheidung zu Befund 1 nötig.

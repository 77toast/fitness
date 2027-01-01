# Fitness Tracker

Persönlicher Meal-Prep- und Trainings-Tracker als installierbare Web-App (PWA). Kein Backend, kein Build-Step – reines HTML/CSS/JS in einer `index.html`.

## Zweck

Günstiger Essensplan mit wenig Kochaufwand (Porridge mit Whey, Mandelmus und Beeren, kleiner Shake, Nudeln mit Hähnchen oder Hackbällchen, abends etwas aus dem Airfryer, Käsebrot) mit täglicher Abhak-Funktion, Makro-Tracking (Kcal/Protein/Carbs/Fett), frei hinzufügbaren Extras mit automatischer Nährwert-Suche, einem Vorrats-System (Pantry), einer automatisch generierten Einkaufsliste und einem 4er-Split (Oberkörper A/B, Unterkörper A/B im Wechsel) mit Satz-Tracking und Verlauf.

## Tech-Stack

- Reines HTML/CSS/JS, eine einzige Datei (`index.html`)
- Kein Framework, kein Build-Tool, keine Dependencies
- Nährwert-Suche über die [Open Food Facts API](https://world.openfoodfacts.org/data) (kostenlos, kein API-Key, CORS erlaubt, läuft clientseitig)
- Persistenz über `localStorage` im Browser (client-seitig, kein Server, kein Account)
- Gehostet über **GitHub Pages** unter `77toast.github.io/fitness`

## Scope

Der Fitness Tracker lebt vollständig im Repo `77toast/fitness` und ist unter `77toast.github.io/fitness` erreichbar. Alles zu diesem Projekt gehört ausschließlich hierher — **niemals Dateien im `<username>.github.io`-Hauptrepo oder in einem anderen Repo des Accounts anfassen.**

## Datenmodell (in `index.html`, im `<script>`-Teil)

- `POOLS` – fünf Kategorien (`fruehstueck`, `shake_am`, `mittag`, `abend`, `shake_pm`), jeweils aus `id`, `title`, `short`, `kcal`, `protein`, `carbs`, `fat`, `ingredients[]` (inkl. `pantryKey` zur Verknüpfung mit dem Vorrat) und `steps[]`. Dazu `cost`, die groben Zutatenkosten in Euro. Gibt es mehrere Optionen, erscheint im Rezept "Andere Variante nehmen".
- `bowlInfo()` – Mittags-Rotation: ab `BOWL_START` (Di 1.12.2026) immer 3 Tage Hähnchen, dann 3 Tage Hackbällchen. Wählt Mittag- und Abendessen (Tag 1 Eier, Tag 2 Fischstäbchen, Tag 3 Hähnchen) automatisch vor und steuert die Hinweiskarten "Heute Abend auftauen" und "Heute Abend Boxen machen".
- `SLOTS` – 5 feste Tages-Slots (Morgens, Shake, Mittag, Abend, Snack), jeder verweist auf einen Pool. `defaultOptionFor()` liefert die Standard-Option, ein gespeicherter Tagesstand mit unbekannter Option wird darauf zurückgesetzt.
- `DEFAULT_PANTRY` – Startliste mit den 18 Zutaten des Plans, **alle mit Menge 0**, Name mit Wochenmenge (z. B. "Eier (21/Woche)"). Wird nur angelegt, wenn noch nie ein Vorrat gespeichert wurde. Einträge haben `key`, `name`, `unit`, `qty`, `low` (Schwellenwert für "wird knapp").
- `pantryKeyFor(name, existing)` leitet den `key` aus dem eingegebenen Namen ab (kleingeschrieben, Umlaute transliteriert, Sonderzeichen raus): "Hähnchen" → `haehnchen`. Genau diese Slugs stehen als `pantryKey` an den Zutaten in `POOLS`, dadurch greift die "vorhanden"/"wenig da"-Anzeige in den Rezepten, sobald du die Zutat unter ihrem normalen Namen anlegst. Zutaten ohne passenden Vorratseintrag zeigen einfach kein Label.
- `WORKOUTS` – vier Trainingstage (`oa`, `ua`, `ob`, `ub` = Oberkörper A, Unterkörper A, Oberkörper B, Unterkörper B), Reihenfolge in `DAY_ORDER`. Je `label`, `short` und `exercises[]` aus `id`, `name`, `sets`, `reps`, `mg` und `alts[]`. Übungen, die an zwei Tagen vorkommen (Beinbeuger), haben am B-Tag eine eigene ID mit `_b`, damit die Rotation eindeutig bleibt.

## State / Storage-Keys (localStorage)

| Key | Inhalt | Reset |
| --- | --- | --- |
| `mealtracker_day2_<Jahr>-<Monat>-<Tag>` | Tagesstatus: gewählte Option + abgehakt pro Slot, plus `extras[]` | nach 60 Tagen (`cleanupOldDayKeys`) |
| `fitnesstracker_workout_<YYYY-MM-DD>` | welcher Trainingstag heute gewählt ist | täglich (`cleanupOldDayKeys`) |
| `fitnesstracker_history` | `{ übungsId: [ { date, sets: [{kg, reps, rpe?}] } ] }` – gesamte Trainingshistorie, `rpe` optional | nie |
| `mealtracker_pantry_v3` | dauerhafter Vorrat (startet als Checkliste mit Menge 0) | nie |
| `fitnesstracker_plan_version` | Planversion für einmalige Migrationen: v3 verwirft alte Tagesziele und abgehakte Listeneinträge, v4 setzt "knapp ab" bei langlebigen Zutaten (Öl, Gewürze, Whey, Erdnussbutter, TK-Hähnchen) auf 0, v7 stellt den Vorrat auf den Airfryer-Plan um (Mengen bleiben) | einmalig |
| `mealtracker_shop_manual` | manuell hinzugefügte Einkaufslisten-Einträge als `{id, name}` | nie |
| `mealtracker_shop_checked` | abgehakte Einkaufslisten-Einträge | nie |
| `mealtracker_expanded` / `mealtracker_switchopen` | UI-State (offene Rezepte/Auswahl-Panels) | nie |
| `fitnesstracker_unlocked` | Passwort-Flag (gesetzter Hash), schaltet die Seite ohne erneute Eingabe frei | bei Passwortwechsel / "Seite sperren" |
| `fitnesstracker_goals` | eigene Tagesziele für Kcal/P/C/F und Wasser | nie |
| `fitnesstracker_weight` | `[{ date, kg }]` – Gewichtsverlauf | nie |
| `fitnesstracker_extra_recent` | die letzten 10 Extras für die Schnellauswahl-Chips | nie |
| `fitnesstracker_daylog` | `{ "YYYY-MM-DD": { kcal, protein, meals } }` – Tageszusammenfassungen für die Wochenübersicht, auf 120 Tage begrenzt | rollierend |
| `fitnesstracker_measurements` | `[{ date, waist?, chest?, hips?, arm?, thigh? }]` – Körpermaße | nie |
| `fitnesstracker_best_streak` | längster je erreichter Streak (Zahl), Basis für die Streak-Badges | nie |
| `fitnesstracker_bar_weight` | zuletzt genutztes Stangengewicht im Platten-/Warm-up-Rechner | nie |
| `fitnesstracker_ex_choice` | `{ slotId: variantenId }` – gewählte Übungs-Variante pro Slot, Standard-Übung wird nicht gespeichert | nie |
| `fitnesstracker_calc_inputs` | zuletzt genutzte Eingaben des TDEE-Rechners (ohne Gewicht, das kommt vom Gewichts-Tracking) | nie |
| `fitnesstracker_build` | `{ level, since, snooze }` – Stufe der Extra-Portion (0-3), Datum der letzten Änderung, Hinweis ausgeblendet bis | nie |
| `fitnesstracker_rest` | gewählte Satzpause in Sekunden | nie |
| `fitnesstracker_theme` | `auto`, `light` oder `dark` | nie |

Die Trainings**historie** liegt bewusst nicht im Tages-Key – sie überlebt den täglichen Reset, nur die Auswahl des Trainingstags nicht.

## Aufbau der Oberfläche

Navigation unten mit vier Bereichen (`today`, `workout`, `shop`, `more`, jeweils `#view-…`) und dem Plus-Knopf in der Mitte. Eingaben, die man nicht ständig braucht, liegen in `<dialog>`-Blättern, die von unten aufgehen (`foodSheet`, `measureSheet`, `settingsSheet`), geöffnet über `data-sheet="<id>"`.

- Farben stehen als CSS-Variablen oben im `<style>`-Teil, hell und dunkel. `data-theme` am `<html>` setzt `applyTheme()` vor dem ersten Zeichnen.
- `viewDay` ist der angezeigte Tag (`null` = heute). Mahlzeiten, Extras und Wasser arbeiten immer auf diesem Tag, das Training immer auf heute.
- `toast(text, undo)` zeigt Meldungen, optional mit "Rückgängig". Jede Änderung an Tag oder Trainingshistorie schließt eine offene Meldung, damit "Rückgängig" nie neuere Eingaben überschreibt.
- `PICS` enthält die Zeichnungen der Mahlzeiten (SVG, Schlüssel = Options-ID aus `POOLS`), `bodyMap(levels)` zeichnet die Muskelkarte aus den `mg`-Werten der Übungen. Neue Mahlzeit oder Muskelgruppe → dort ergänzen.

## Aktueller Funktionsumfang

**Heute**
- Kalorienring mit Rest, gegessen und Ziel, dazu Balken für Protein, Carbs und Fett. Verglichen wird mit den eigenen Zielen, sonst mit der Summe des Tagesplans (Budget-Aufbauplan für 60 kg: **ca. 2700-2755 kcal · 151-177g Protein, grob 5,40-6,30 € am Tag**)
- Wochenleiste: die letzten 7 Tage mit Kalorienring. Antippen öffnet den Tag zum Anschauen und Nachtragen. Von Tagen vor dieser Funktion gibt es nur die Summe aus dem Tageslog
- Fünf Essenszeiten: Porridge, kleiner Whey-Shake, Nudeln mit Hähnchen oder Hackbällchen (je 3 Tage im Wechsel), abends im Wechsel Eier auf Brot, Fischstäbchen oder Hähnchen mit Kartoffelecken aus dem Airfryer, Käsebrot mit Banane. Häkchen rechts = gegessen, Antippen der Karte = Rezept mit Vorratsanzeige
- Hinweiskarte "Heute Abend auftauen" am zweiten und "Heute Abend Boxen machen" am letzten Tag eines Blocks
- Wasser: Gläser à 250ml antippen
- **Extras** über den Plus-Knopf: Suche bei Open Food Facts, Barcode-Scan (nur wo der Browser `BarcodeDetector` kann), eigene Eingabe, Schnellauswahl der letzten 10

**Training**
- 4er-Split im Wechsel, der nächste Tag wird aus der Historie vorgeschlagen. Die Muskelkarte zeigt, was heute dran ist
- Übungen als aufklappbare Karten, die erste offene ist auf. Nach dem letzten geplanten Satz geht die nächste auf
- Gewicht und Wiederholungen mit großen Plus/Minus-Tasten, RPE freiwillig. Dazu letztes Mal, Bestleistung, Steigerungsvorschlag und Rekord-Marke
- Verlauf mit geschätztem 1RM (Epley) und nachträglich änderbaren Sätzen, Scheiben- und Aufwärmrechner
- Satzpause (90s / 2min / 3min, Auswahl wird gemerkt) startet nach jedem Satz und bleibt in allen Bereichen sichtbar
- Sätze pro Muskelgruppe der letzten 7 Tage als Muskelkarte und Balken. Alternativen pro Übung (`alts`) unter "Andere Übung", dort stehen auch die aus dem Plan gestrichenen

**Einkauf**
- *Liste*: alles Knappe aus dem Vorrat plus eigene Einträge, als Text kopierbar. Die Zahl am Symbol zeigt offene Posten
- *Vorrat*: Mengen mit +/−, Schwelle "Knapp ab" pro Zutat. Neue Einträge starten bei Menge 2 mit Schwelle 1

**Fortschritt**
- *Dein Aufbau*: `buildStatus()` berechnet aus den Wiegungen der letzten 4 Wochen (mindestens 4 über 10 Tage) die Zunahme pro Woche. Unter 0,15 kg schlägt die App die nächste Extra-Portion vor (`POOLS.plus`, 3 Stufen, eigener Slot `plus` im Tagesstand), über 0,4 kg eine Stufe weniger. Wurden im Schnitt unter 90 % des Plans gegessen, kommt stattdessen der Hinweis, erst den Plan zu schaffen. Nach jeder Änderung zählen nur Wiegungen ab diesem Tag
- Auf *Heute* erscheint der Vorschlag als Karte, sonst nach 3 Tagen ohne Wiegung eine Erinnerung mit Eingabefeld
- Streak und Rekord, Kalorien der Woche als Balken (grün ab 90 % des Ziels), Gewichtskurve, Körpermaße, 12-Wochen-Übersicht (eine Zeile pro Wochentag), Auszeichnungen

**Einstellungen** (Regler-Symbol)
- Installieren, Hell/Dunkel/wie Gerät, Tagesziele samt TDEE-Rechner (Mifflin-St-Jeor), Backup teilen/herunterladen/einspielen, Sperren und Passwort-Hash. Der Passwort-Flag wird nicht mitgesichert

**Als App installieren**
- Langer Druck aufs App-Icon zeigt Schnellzugriffe (`shortcuts` in `manifest.json`, ausgewertet über `?go=`)
- `manifest.json` + `sw.js` machen die Seite zur PWA: über "Zum Startbildschirm hinzufügen" bekommst du ein App-Icon, Vollbild ohne Browserleiste und Offline-Betrieb
- Der Service Worker läuft **network-first** – ein neuer Push kommt sofort an, der Cache springt nur ein, wenn kein Netz da ist. Anfragen an Open Food Facts werden nie gecacht.
- Icons (`icon-192.png`, `icon-512.png`) werden von `tools/make_icons.py` erzeugt

**Tageswechsel**
- Um Mitternacht beginnt ein neuer, leerer Tag. Die letzten 60 Tage bleiben gespeichert, nur der gewählte Trainingstag wird verworfen. Vorrat, Liste, Historie, Gewicht und Ziele bleiben bestehen

## Passwort einrichten

Die Seite startet gesperrt. Der Schutz ist rein clientseitig: `index.html` enthält den **SHA-256-Hash** des Passworts, nicht das Klartext-Passwort.

1. Seite öffnen – solange `PASSWORD_HASH` leer ist, zeigt die Startmaske einen Generator
2. Wunschpasswort eintippen → "Hash erzeugen" → angezeigten Hex-String kopieren
3. In `index.html` oben im `<script>`-Teil einsetzen: `const PASSWORD_HASH = "<hash>";`
4. Committen und pushen

Danach fragt die Seite beim ersten Aufruf pro Gerät nach dem Passwort und merkt sich die Freigabe in `localStorage`. Solange kein Hash gesetzt ist, gibt es zusätzlich den Link "Ohne Passwort öffnen".

**Passwort später ändern:** in den Einstellungen unter *Zugang* das neue Passwort eintippen und auf *Hash* tippen — der Hash wird angezeigt und in die Zwischenablage gelegt. Ihn wie oben bei `PASSWORD_HASH` einsetzen, committen, pushen. Bis zum Push gilt das alte Passwort weiter. Das Passwort selbst wird nirgends gespeichert oder übertragen, die Berechnung läuft lokal über `crypto.subtle`.

**Das ist kein echter Zugriffsschutz.** GitHub Pages liefert die Datei an jeden aus, der die URL kennt; wer den Quelltext liest, sieht die Struktur der Seite, und die Daten liegen ohnehin nur lokal im Browser. Es hält neugierige Blicke ab, mehr nicht.

Wenn echter Schutz gewünscht ist: statt GitHub Pages auf **Netlify** oder **Vercel** deployen (beide kostenlos, beide bieten serverseitigen Passwortschutz/Basic Auth, Deploy direkt aus dem GitHub-Repo). Dann ist die URL allerdings nicht mehr `77toast.github.io/fitness`.

## Bekannte Einschränkungen

- Daten sind rein lokal im Browser (`localStorage`) – kein Sync zwischen Geräten. Ein Backup gibt es nur manuell über das Backup in den Einstellungen, nichts passiert automatisch
- Keine Nutzerkonten/Auth (siehe Passwort-Abschnitt oben)
- Übungen im Trainingsplan sind fest im Code (`WORKOUTS`), nicht über die UI editierbar — austauschen lassen sie sich nur über die hinterlegten Alternativen
- Open Food Facts ist eine Community-Datenbank: Nährwerte einzelner Produkte können fehlen oder ungenau sein

## Mögliche weitere Ausbauideen

- Übungen über die UI hinzufügen/umbenennen/löschen (aktuell fest in `WORKOUTS`)
- Eigene Rezepte über die UI anlegen statt in `POOLS`
- Weitere Trainingsplan-Varianten (PPL, Ganzkörper) neben dem 4er-Split
- Supersätze/Drop-Sets als eigene Satz-Typen (JEFIT-Feature)
- Fortschrittsfotos (wie bei JEFIT) — technisch machbar über `localStorage`/IndexedDB, aber Speicherplatz im Browser ist begrenzt
- Sparklines pro Körpermaß statt nur Zahl + Trend

## Deployment

Einfache statische Seite, kein Build nötig:

1. Repo `fitness` unter dem Account `77toast` anlegen
2. `index.html` ins Repo-Root pushen
3. Settings → Pages → Branch `main` → Save
4. Live unter `77toast.github.io/fitness`

Bei Änderungen: `index.html` committen und pushen, Pages baut automatisch neu.

### Lokal testen

`localStorage` und die Passwortprüfung (`crypto.subtle`) brauchen einen echten Origin – per Doppelklick über `file://` geöffnet funktioniert die Seite nicht. Stattdessen:

```bash
python -m http.server 8777 --directory .
```

Dann `http://localhost:8777` im Browser öffnen.

# Changelog

Alle nennenswerten Änderungen an DiskAtlas werden in dieser Datei dokumentiert.

Das Format basiert auf [Keep a Changelog](https://keepachangelog.com/de/1.1.0/),
die Versionierung folgt [Semantic Versioning](https://semver.org/lang/de/).

**Pflege:** Jede Änderung wird sofort unter `[Unreleased]` in der passenden Rubrik
(`Hinzugefügt`, `Geändert`, `Veraltet`, `Entfernt`, `Behoben`, `Sicherheit`) eingetragen.
Ein Release entsteht mit `python scripts/bump_version.py patch|minor|major`.

## [Unreleased]

## [0.10.5] - 2026-11-30

### Behoben
- **Weboberfläche stand still, während ein Agent indiziert** (gemeldet 30.11.: ein Klick dauerte
  bis zu zwei Minuten, gemessen 118 s). Die Anmeldeprüfung lief für jede Anfrage direkt in der
  Ereignisschleife des Servers und schrieb bei Agenten „zuletzt gesehen“; war die Datenbank durch
  das Einfügen der Dateiliste gesperrt, wartete sie bis zu 30 s – und mit ihr alle anderen
  Anfragen. Jetzt läuft die Prüfung im Threadpool, und „zuletzt gesehen“ wartet höchstens 1 s
  (sonst wird es beim nächsten Mal nachgeholt).

## [0.10.4] - 2026-11-14

### Geändert
- **iPhone-App: ruhigeres Kamerabild** (Wünsche vom 14.11.).
  - **Details nur auf Tipp:** Eine erkannte Platte öffnet keine Karte mehr; erst ein Tipp auf
    ihre Beschriftung oder ihren Rahmen zeigt die Details (schließen mit ✕). Getippte
    Seriennummern zeigen die Karte weiterhin direkt.
  - **Live-Rahmen:** schlanke Rahmen (mit dunklem Saum, auf hellen Etiketten sichtbar), die
    genau so lange stehen, wie der Barcode im Bild ist – kein Nachziehen mehr. Der Hilfsrahmen
    ist nur noch eine dezente gestrichelte Linie ohne Abdunklung; abwechselnd wird er in voller
    Auflösung und das ganze Bild ausgewertet, damit auch viele Platten gleichzeitig erkannt werden.
  - **Beschriftung ohne Überlappung**, auch bei zehn Platten im Bild: kleine Schilder über,
    unter oder neben dem Rahmen, gekürzt, wenn nötig.
  - **Einstellbar (⚙):** welche Angaben auf den Schildern stehen – Name (Standard), Seriennummer,
    Ort, Lagerort, Labels, Gesundheit, Größe, Modell; gespeichert je Gerät.
  - **Suchen:** nur die gesuchte Platte grün mit Namen, alle anderen Barcodes dezent rot ohne
    Text; „Gefunden“ kleiner am unteren Rand.

## [0.10.3] - 2026-11-14

### Hinzugefügt
- **Dashboard merkt sich die Filter** (Wunsch 14.11.): Suche, Gesundheit, Verbindung, Label,
  Dateisystem, Belegung, Client, Gruppierung und Sortierung bleiben erhalten, wenn du eine Platte
  öffnest oder bearbeitest und über *Dashboard* zurückkommst (Cookie im Browser, ein Jahr).
  *Filter zurücksetzen* in der Filterleiste löscht sie; leerst du alle Filter von Hand, ebenso.

## [0.10.2] - 2026-11-14

### Geändert
- **iPhone-App erkennt Barcodes zuverlässiger** (gemeldet 14.11.: nichts erkannt). Statt des
  JavaScript-ZXing liest jetzt **zxing-cpp als WebAssembly** (lokal ausgeliefert, Paket
  `barcode-detector`) – auch mehrere Codes je Bild, mit Position. Die Kamera liefert bis zu 4K,
  ausgewertet wird der Bereich um den Rahmen in voller Auflösung (jedes vierte Bild das ganze
  Bild). Wird einige Sekunden nichts erkannt, erscheint der Hinweis „näher ran“; bietet die Kamera
  Zoom, gibt es einen 2×-Knopf. Die alte ZXing-Bibliothek bleibt als Rückfall.

## [0.10.1] - 2026-11-14

### Behoben
- **Seiten ohne Gestaltung und ohne Funktion hinter HTTPS-Proxys** (z. B. `tailscale serve`, SWAG):
  CSS, JavaScript und Symbole wurden mit absoluter Adresse eingebunden. Da der Container hinter dem
  Proxy nur HTTP sieht, entstanden `http://…`-Adressen, die der Browser auf einer HTTPS-Seite
  blockiert – die iPhone-App war ungestaltet, ihre Knöpfe ohne Funktion. Jetzt relative Pfade
  (`/static/…`) auf allen Seiten.

## [0.10.0] - 2026-11-14

### Hinzugefügt
- **iPhone-App neu gestaltet** (installierbare PWA, Startseite des Home-Bildschirm-Symbols): Vollbild-
  Kamera mit zwei Modi. **Info** markiert den erkannten Barcode im Bild und zeigt darunter die Platte
  (Ort: Schacht, angeschlossen oder Lagerort; Gesundheit, Labels, Dateien; Lagerort direkt
  änderbar; „Diese Platte suchen“). **Suchen**: Platte wählen (Liste mit Suche, oder auf der
  Plattenseite *📷 Mit dem iPhone suchen*), dann über die Etiketten fahren – die richtige wird grün
  mit „GEFUNDEN“, Ton und Rahmen markiert, andere erkannte Platten rot mit Namen. Die App lädt ein
  kompaktes Verzeichnis der sichtbaren Platten (`/api/v1/scan/index`) und erkennt damit sofort,
  auch bei schlechtem WLAN; ein Service Worker hält die App-Dateien für schnellen Start vor.
  Erkennung mit dem eingebauten `BarcodeDetector`, wo vorhanden (mehrere Codes je Bild), sonst
  ZXing; Lichtknopf, wenn das Gerät eine steuerbare Taschenlampe hat; Direktlink `/scan?code=…`;
  App-Kurzbefehle „Platte erkennen“ und „Platte suchen“ im Manifest.
- Entwicklung: Befehl **`/SessionEnde`** für Claude Code (`.claude/commands/SessionEnde.md`). Er
  bringt am Ende einer Sitzung Memory, CHANGELOG, ROADMAP, PROJECT.md und `docs/CLAUDE.md` auf den
  aktuellen Stand und reicht die Dokumente als Pull Request ein.

## [0.9.1] - 2026-10-26

### Behoben
- **„database is locked“ beim Indizieren großer Platten** (Migration `0017`; gemeldet mit dem
  Container-Log vom 25.10.). Der Server löschte beim Abschluss einer Indizierung den alten Index
  (bei der Systemplatte 846 000 Zeilen) und beim Start die Reste abgebrochener Läufe jeweils in
  einem Rutsch und baute den Ordnerindex in derselben Transaktion – auf Unraid (`/mnt/user`, FUSE)
  sperrte das die Datenbank länger als 30 Sekunden, Heartbeats und Datei-Stücke scheiterten mit
  Fehler 500. Jetzt schaltet der Abschluss nur noch um (0,13 s statt Minuten); alte Zeilen räumt
  ein Hintergrund-Aufräumer in Häppchen von 5 000 Zeilen mit Pausen weg, und der Ordnerindex wird
  erst gelesen und dann kurz geschrieben. Die Aktualisierung „Client zuletzt gesehen“ lässt bei
  einer Sperre keine Anfrage mehr scheitern.

### Geändert
- Unraid: Empfehlung, den Datenpfad bei vorhandenem Cache-Pool auf `/mnt/cache/appdata/diskatlas`
  zu legen (Vorlage und `docs/UNRAID.md`).

### Geändert
- **Laufende Indizierung als kompakte Anzeige in der Kopfleiste** statt als breites Banner, das
  oben klebte und das aufgeklappte Benutzermenü verdeckte: pulsierender Punkt, Plattenname und
  Dateizahl (auf schmalen Bildschirmen nur Punkt und Zahl), Klick führt zur Platte, der Tooltip
  nennt alle laufenden Indizierungen und den Hinweis „bitte nicht abziehen“. Sie wird gleich beim
  Seitenaufbau mitgeliefert (kein Flackern) und alle 3 Sekunden aktualisiert.

### Hinzugefügt
- **Server-Meldungen** unter *Verwaltung*: die letzten 50 Warnungen und Fehler des Servers seit dem
  Start mit Uhrzeit und Ursache – zur Fehlersuche ohne `docker logs`.

## [0.9.0] - 2026-10-25

### Hinzugefügt
- **Altbestand importieren:** Platten einer alten DiskAtlas-Datenbank (z. B. aus dem Betrieb „Nur
  dieser PC“) samt Partitionen, Dateiindex, SMART-Verlauf, eigenen Angaben und Labels in die
  laufende Datenbank übernehmen und einem Benutzer geben – im Browser unter *Verwaltung →
  Altbestand importieren* (läuft im Hintergrund mit Fortschritt) oder auf dem Server mit
  `diskatlas db import DATEI --user NAME`. Schon bekannte Platten werden übersprungen, die Quelle
  bleibt unverändert (Kopie per SQLite-Backup, alte Schemastände werden auf der Kopie
  aktualisiert). Geschrieben wird in kleinen Transaktionen, eine Platte wird erst am Ende aktiv;
  ein abgebrochener Import setzt beim erneuten Start fort. An echten Daten geprüft: 45 Platten mit
  580 654 Dateien in rund 30 Sekunden.

### Geändert
- Anleitung „Lokale Daten übernehmen“ (`docs/UNRAID.md`): Import statt Ersetzen der Datenbank (das
  würde seit den Benutzerkonten Benutzer und Clients löschen).

## [0.8.0] - 2026-10-25

### Hinzugefügt
- **Export als CSV und JSON** (Roadmap M3): die Plattenliste mit den aktuellen Dashboard-Filtern
  (Link in der Filterleiste), Suchtreffer (Dateisuche) und die Dateiliste einer Platte
  (Plattenseite). CSV mit Semikolon und BOM, öffnet sich direkt in Excel/LibreOffice; Zellen, die
  wie Formeln beginnen, werden entschärft. Dateilisten werden gestreamt (bis 2 Mio. Zeilen); es
  gelten die Sichtrechte und „Systemplatten ausblenden“.
- **Relay: Fortsetzen statt Neustart** (Roadmap M3): Bricht eine Übertragung zwischen zwei
  Rechnern ab (Netz, Neustart, abgelaufene Lease), geht es beim nächsten Versuch beim letzten
  bestätigten Stück weiter: Der Server behält den Relay-Stand, der Sender seinen Einmal-Schlüssel
  (nur zusammen mit unveränderter Quelle, sonst neuer Schlüssel und Neubeginn – AES-GCM-Nonces
  werden nie mit anderem Inhalt wiederverwendet), der Empfänger seine Teildatei. Fehlt etwas,
  beginnen beide Seiten sauber von vorn. Nur endgültig beendete Übertragungen räumen auf; Reste
  älter als 15 Tage entfernt der Agent selbst.
- **Fortschritt laufender Kopien** (Roadmap M3): Die Anfrage zeigt je Datei einen Balken mit
  Prozent (und ob sie über den Server läuft) und lädt sich alle 5 Sekunden neu, solange etwas läuft;
  die Übersicht *Anfragen* zeigt den Gesamtfortschritt. Der Admin sieht unter *Verwaltung* die
  **Relay-Belegung** (belegt/Höchstplatz, Stücke, aktive Übertragungen) – nur Zahlen, keine Inhalte.
- **Agenten-Übersicht** (Migration `0015`, Roadmap M3): Unter *Konto → Meine Clients* steht je
  Client, ob der Agent online ist, welche Version auf welchem System läuft (mit Hinweis „veraltet“,
  wenn sie nicht zum Server passt), ob Kopieren erlaubt ist und der **Fingerabdruck** seines
  Schlüssels für Kopien zwischen Rechnern.
- **Knopf „Jetzt neu scannen“** auf der Plattenseite (Roadmap M3): Der Agent, an dem die Platte
  hängt, liest SMART, Belegung und Dateiindex neu ein. Nur für den Besitzer (und den Admin), nur bei
  angeschlossener Platte und erreichbarem Agenten; ein zweiter Klick legt keinen doppelten Auftrag an.
- **Löschprotokolle automatisch zuordnen** (Migration `0014`, Roadmap M2.3): Neue Seite
  *Löschprotokolle* im Hauptmenü für bis zu 50 PDFs auf einmal. DiskAtlas liest den Text der PDFs
  (neue Abhängigkeit `pypdf`, nur die ersten Seiten) und hängt jedes an die Platte, deren
  Seriennummer darin steht (nur Platten, die der Benutzer ändern darf; Vergleich ohne Leer- und
  Sonderzeichen). Ohne eindeutigen Treffer bleibt es offen und wird von Hand zugeordnet oder
  verworfen; offene Protokolle sieht nur, wer sie hochgeladen hat. Das Erstellungsdatum aus den
  PDF-Metadaten wird angezeigt; Protokolle mit gefundener Seriennummer tragen „✓ Seriennummer“, beim
  Einzel-Upload warnt ein Hinweis, wenn die Seriennummer im PDF fehlt.
- **Löschprotokolle an Platten** (Migration `0013`, Roadmap M2.2): Auf der Plattenseite lassen sich
  PDF-Protokolle (z. B. das Löschzertifikat von nwipe/ShredOS) hochladen, mehrere je Platte, neueste
  zuerst. Nur echte PDFs (Dateianfang `%PDF-`) bis 20 MB; gespeichert unter Zufallsnamen im Ordner
  `attachments/` neben der Datenbank (Docker: `/data/attachments`, sonst `DISKATLAS_ATTACHMENTS_DIR`);
  ausgeliefert nur als Download mit sicheren Kopfzeilen. Hochladen und Entfernen darf der Besitzer
  (und der Admin), herunterladen jeder, der die Platte sehen darf. Bei einer Übernahme bleiben die
  Protokolle an der Platte; wird die Platte gelöscht, fallen sie mit weg. Verwaiste Dateien räumt
  der Server beim Start auf.
- **Label für leere Platten** (Migration `0012`, Roadmap M2.1): Komplett leere Platten bekommen
  automatisch ein Label, Standard **„leer“**, je Benutzer einstellbar auf der Seite *Labels*
  (leeres Feld = aus; Hinweis auf der Konto-Seite). Leer heißt: keine Partition (typisch nach
  nwipe), Partitionen ohne Dateisystem, oder alle Dateisysteme indiziert mit zusammen 0 Dateien.
  Unlesbare Dateisysteme (verschlüsselt, unbekannt, nicht eingehängt) zählen nicht, ebenso wenig
  ein Index mit 0 Dateien bei deutlich belegtem Speicher. Sobald wieder Dateien drauf sind, nimmt
  DiskAtlas das Label ab – nur das selbst gesetzte; von Hand gesetzte bleiben, von Hand
  abgenommene werden nicht erneut angeheftet. Ein neuer Name in der Einstellung benennt das
  bestehende Label um (und umgekehrt). Beim Serverstart werden auch Platten im Regal bewertet.

### Sicherheit
- **Gemerkte Schlüssel der Zielrechner:** Beim ersten Senden über den Relay merkt sich der Agent den
  Schlüssel des Ziels; liefert der Server später einen anderen, sendet er nicht und meldet es am
  Rechner. Das Einstellungsfenster zeigt unter *Sicherheit* den eigenen Fingerabdruck und die
  bekannten Zielrechner (mit „vergessen“, z. B. nach Neuinstallation dort). Damit kann ein später
  manipulierter Server keinen fremden Schlüssel mehr unterschieben.

### Behoben
- **Indizierung „lief“ wochenlang und blockierte** (Banner „bitte nicht abziehen“, Umbenennen
  gesperrt; Migration `0016`). Verlor der Agent mitten in der Indizierung die Verbindung (z. B.
  Ruhezustand), erfuhr der Server nie vom Abbruch, und der Agent versuchte es erst nach 24 Stunden
  erneut. Jetzt gilt eine Indizierung ohne Fortschritt seit 30 Minuten als abgebrochen (auch alte,
  schon hängende), der Agent versucht einen gescheiterten Scan nach 10 Minuten erneut (danach mit
  wachsendem Abstand bis 4 Stunden), Reste abgebrochener Läufe werden beim nächsten Start in Stücken
  gelöscht, und das Banner zählt nur den laufenden Durchlauf (statt aller Reste: daher 1,11 Mio.
  statt 846.000 Dateien) – das entlastet auch die Datenbank.
- **Umbenennen von Volumes war im Server-Betrieb gesperrt** („Agent meldet sich gerade nicht“), weil
  die Plattenseite den Agenten-Zustand seit 0.6.0 unter dem Rechnernamen statt je Client suchte.
- **CI hing unter Windows**, weil pytest einen Testparameter mit 20 MB im Fehlerbericht ausgab. Die
  Testdaten entstehen jetzt im Test; außerdem bricht `pytest-timeout` hängende Tests nach 5 Minuten
  ab und jeder CI-Lauf hat ein Zeitlimit von 30 Minuten.
- **Ablage-Ordner nur neben der benutzten Datenbank.** Relay- und Anhang-Ordner richten sich jetzt
  nach der tatsächlich geöffneten Datenbank statt nach der Konfiguration; sonst hätte ein Server mit
  anderer Datenbank (z. B. in Tests) beim Aufräumen Dateien im Standard-Datenordner angefasst.
- **Gelöschte Platten tauchten weiter in der Dateisuche auf.** Verschwindet eine Partition (Platte
  gelöscht oder neu partitioniert), verwirft der Server jetzt ihren Dateiindex, statt ihn nur als
  „nicht vorhanden“ zu markieren.

### Geändert
- **Dokumente aufgeräumt:** `CHANGELOG.md` und `CLAUDE.md` liegen jetzt in `docs/` (im Hauptordner
  bindet eine kurze `CLAUDE.md` die Hinweise ein); neue **[Roadmap](ROADMAP.md)** mit Erledigtem,
  Offenem und Reihenfolge, sie ersetzt die Liste in PROJECT.md §8. Die Release-Skripte lesen den
  CHANGELOG am neuen Ort.

## [0.7.0] - 2026-09-27

### Sicherheit
- **Schutz vor Fremdseiten-Anfragen (CSRF):** Zustandsändernde Anfragen (POST/PUT/PATCH/DELETE) mit
  fremdem `Origin`/`Referer` werden abgelehnt (auch hinter Reverse-Proxy per `X-Forwarded-Host`);
  Agenten mit Token sind nicht betroffen.

### Geändert
- **„Datei anfordern“ ist jetzt standardmäßig freigeschaltet** (`copy_enabled = true`, abschaltbar mit
  `DISKATLAS_COPY_ENABLED=false`). Die Agenten kopieren weiterhin nur mit `allow_transfer` am Rechner.
- **Benutzermenü** rechts in der Kopfleiste (Kreis mit Anfangsbuchstabe, Name, Rolle) statt des einzeln
  stehenden „Abmelden“-Knopfes: *Konto*, *Übernahmen* (mit Zähler), *Verwaltung* (Admin), *Abmelden*.
  Funktioniert ohne JavaScript, Esc/Klick daneben schließt es.
- **„Master“ heißt jetzt „Admin“** (Oberfläche, Doku, Anmeldename des ersten Kontos). Ein bestehendes
  Konto „Master“ wird beim Start zu „Admin“ umbenannt (Passwort bleibt).
- **`DISKATLAS_PASSWORD` nur noch beim allerersten Start nötig.** Existiert schon ein Benutzer, startet
  der Container auch ohne die Variable (Unraid-Vorlage: nicht mehr Pflicht, `docker-compose.yml`
  ohne Abbruch). Ohne Benutzer und ohne Passwort verweigert ein im Netz lauschender Server weiter den Start.

### Hinzugefügt
- Anleitung „Dateien anfordern“ in `docs/UNRAID.md`, README (englisch und deutsch); Unraid-Vorlage und
  `docker-compose.yml` kennen `DISKATLAS_RELAY_MAX_BYTES`.
- **Relay: Kopien zwischen verschiedenen Rechnern.** Liegen Quelle und Ziel an verschiedenen Clients,
  läuft die Datei über den Server – **Ende-zu-Ende verschlüsselt** (X25519 + AES-256-GCM; nur die
  Agenten kennen die Schlüssel, der Server sieht Chiffretext unter Zufallsnamen, keine Dateinamen,
  Inhalte oder Schlüssel; verfälschte, vertauschte oder fehlende Stücke fallen auf, die Prüfsumme
  wird am Ziel verglichen). **Strikt seriell:** höchstens eine Datei gleichzeitig, davon immer nur
  ein Stück (8 MiB) im Relay – das nächste geht erst hoch, wenn der Empfänger das vorige quittiert hat
  und der Server es gelöscht hat. Zusätzlich begrenzt `DISKATLAS_RELAY_MAX_BYTES` (Standard 20 GiB)
  den Platz; ist er voll, wartet der Sender. Abbrechen, entzogene Berechtigung, abgelaufene Lease und
  Serverneustart räumen den Relay auf. Der Agent braucht dafür das Paket `cryptography`
  (in den Agent-Programmen enthalten; `pip install "diskatlas[transfer]"`).
- **Agent führt „Datei anfordern“ aus (lokale Kopie, Migration `0011`)**: Nur mit dem neuen Haken
  *„Angeforderte Dateien kopieren erlauben“* (Tray-Einstellungen bzw. `allow_transfer = true`,
  Standard **aus**) holt der Agent Kopieraufträge ab. Laufwerke und Pfade leitet er aus seiner eigenen
  Erkennung ab, Systemvolumes werden nie kopiert; Pfade laufen durch `safepath` (kein `..`, keine
  absoluten Pfade/Laufwerksbuchstaben/NTFS-Streams/reservierten Namen, keine Symlinks/Junctions aus dem
  Volume heraus, nur reguläre Dateien). Geschrieben wird in eine Teildatei, geprüft (SHA-256), dann ohne
  Überschreiben umbenannt (Kollision: `name (1).ext`); Änderungszeit bleibt erhalten. Der Server
  liefert Aufträge nur an den Ziel-Client, Fortschritt und Ergebnis nimmt er nur von dem Client, der den
  Auftrag übernommen hat; Zurückziehen oder entzogene Berechtigung brechen einen laufenden Auftrag ab.
  Fehlt eine Platte, erhält ihr Besitzer einen Hinweis (Tray-Meldung, höchstens einmal je Platte und Tag)
  und sieht sie unter *Anfragen → Bitte Platte anschließen*. Kopien zwischen verschiedenen Clients
  (Relay) folgen im nächsten Schritt.
- **„Datei anfordern“ (Server-Seite, Migration `0010`)**, hinter dem Schalter `copy_enabled` /
  `DISKATLAS_COPY_ENABLED` (Standard aus, bis die Agenten-Seite folgt): Aus dem Dateibrowser und den
  Suchergebnissen lassen sich Dateien und ganze Ordner (bis 2000 Dateien je Anfrage) anfordern. Ziel
  ist ein Ordner auf einer angeschlossenen, eigenen Nicht-System-Platte eines eigenen Clients (als
  Standard je Client merkbar). Eigene Dateien werden direkt eingeplant, sonst entscheidet die
  Kopierberechtigung der Freigabe: *nie* → abgelehnt, *nachfragen* → der Besitzer stimmt unter
  *Anfragen* je Datei zu, *immer* → eingeplant. Ist eine Platte nicht angeschlossen, wartet die Datei
  (bis 14 Tage) und geht beim nächsten Heartbeat weiter. Der Admin hat keinen Sonderstatus; fremde
  Platten ohne Freigabe sind nicht auswählbar. Neuer Menüpunkt *Anfragen* mit Zähler.
- **Kopierberechtigung je Freigabe** (Migration `0009`): Neben der Lesefreigabe legt der Besitzer je
  Benutzer fest, ob Dateien der Platte angefordert (kopiert) werden dürfen – *nie erlauben*
  (Standard, auch für bestehende Freigaben), *immer nachfragen* oder *immer erlauben*. Vorbereitung
  für „Datei anfordern“; die Tabelle `client_copy_targets` (Standard-Zielordner je Client) ist angelegt.
- **Dateibrowser** (Migration `0008`): Unter *Dateien* lassen sich Festplatten durchklicken (Ordner und
  Unterordner mit Anzahl und Größe, Pfadleiste, Dateien seitenweise nach Name). Bei Suchergebnissen und
  im Browser steht vor jeder Datei (im Browser auch vor Ordnern) eine Checkbox samt Knopf
  „Datei anfordern“ (noch nicht freigeschaltet, folgt in den nächsten Schritten). Sichtbar sind nur
  eigene und freigegebene Platten. Für den Bestand wird der Ordnerindex bei der ersten Ansicht
  nachgebaut (auf der 576 000-Dateien-Platte 1,4 s).

## [0.6.0] - 2026-09-27

### Geändert (Achtung, bricht bestehende Einrichtungen)
- **Schächte gehören zum Client** (Migration `0007`). Statt einer Zuordnung je Benutzer stellt jeder
  Client unter *Konto → Meine Clients* selbst ein: **Anzahl der Wechselschächte (1–24)** oder den
  Haken **„Keine Wechselschächte“**, und ordnet die vom Agenten gemeldeten SATA-Ports im
  **Assistenten** (`/clients/<id>/bays`, Platte ziehen und wieder stecken) den Schächten zu.
  **Standard für jeden Client: keine Wechselschächte**; die Laufwerke stehen dann einfach in der
  Liste. Das Dashboard zeigt je Client mit Wechselschächten einen Schachtblock (mit Überschrift,
  sobald es mehrere gibt); eine Platte, die im Schacht steckt, steht nur dort. Eine Platte, die an
  einem anderen Client hängt, bleibt in der Liste. Fremde Schachtblöcke, Ports und Client-Ids sieht
  niemand, auch nicht der Master; den Assistenten eines Clients bedient nur sein Besitzer.
  Die Anzahl lässt sich nur verringern, wenn dabei keine zugeordneten Ports wegfallen.
- **Der Portzustand wird je Client statt je Rechnername gespeichert.** Gleiche Rechnernamen bei
  verschiedenen Clients oder Benutzern stören sich nicht mehr; die bisherige Regel „der erste Benutzer
  besitzt den Namen“ gilt nur noch im lokalen Betrieb.
- **Frühere Schachtzuordnung wird übernommen:** Beim ersten Heartbeat mit Ports übernimmt der
  passende Client (gleicher Rechnername oder keiner hinterlegt) die alte Zuordnung des Benutzers
  (der Master zusätzlich die verwaiste aus Version 0.4.0), sofern mindestens ein Port zugeordnet
  war; der Client hat danach Wechselschächte. Andere bleiben bei „keine“.
- `GET /api/v1/bays/live` kennt den Parameter `client_id` (nur eigene Clients, sonst 404) und liefert
  ohne Angabe `clients` (eigene Clients mit Wechselschächten); `host` gilt weiter im lokalen Betrieb.
  `/bays/setup` gibt es nur noch lokal, sonst Weiterleitung zu *Konto*. Die Seriennummer-Suche
  nennt den Schacht des Clients, an dem die Platte zuletzt hing.

### Hinzugefügt
- **„Zuletzt an Client …“** (Migration `0006`): Jede Platte merkt sich den Client, dessen Agent sie
  zuletzt gemeldet hat (beim Scan und beim Heartbeat; nur für Platten des eigenen Benutzers). Auf
  Plattenseite und in der Liste steht „Benutzer / Client“; **Dashboard, Dateisuche und die API**
  (`client=<Id>` bei `/disks` und `/files`, `none` = unbekannt) lassen sich danach **filtern**, die
  Volltextsuche findet auch den Client-Namen, und die Liste kann nach **Client gruppiert** werden.
  Die Auswahl zeigt nur Clients sichtbarer Platten. Beim Löschen eines Clients wird der Verweis
  entfernt. Ohne Anmeldung (lokal) gibt es keine Clients und damit keinen Filter.
  Bestehende Platten zeigen den Client erst nach dem nächsten Scan/Heartbeat („(unbekannt)“).

## [0.5.1] - 2026-09-27

### Behoben
- **Dauerlauf beim Indizieren der Systemplatte.** Der Agent startete einen Neuindex bei *jeder*
  Änderung der Belegung nach 30 s Ruhe – auf einer laufenden Systemplatte (Protokolle, Caches)
  also direkt nach jedem Durchlauf, im Test 78-mal in 2,5 Stunden. Jetzt braucht ein Neuindex
  wegen Datenänderung mindestens 50 MB Änderung (`change_min_bytes`) und 10 Minuten Abstand zum
  letzten Komplett-Scan (`change_min_interval_minutes`); **Systemvolumes lösen ihn nie aus** (dort
  gilt nur `rescan_interval_hours`, standardmäßig 24 h). Ein Datenträger wird außerdem nicht für
  einen weiteren Komplett-Scan vorgemerkt, solange sein Scan läuft. Bei langsamen Servern hatte die
  Dauerschleife zusätzlich Zeitüberschreitungen (HTTP 500) beim Hochladen ausgelöst.
- Ein Test las die echte Konfiguration des Entwicklungsrechners; jetzt isoliert.

## [0.5.0] - 2026-09-26

### Geändert (Achtung, bricht bestehende Einrichtungen)
- **Platten gehören Benutzern** (Phase 3 der Mehrbenutzer-Umstellung, Migration `0005`).
  Wer eine Platte zuerst über seinen Client meldet, ist ihr **Besitzer**. Jeder sieht nur die
  eigenen Platten (samt Dateiliste, Doubletten, Suche, Statistik, Aktivität, Seriennummer-Suche,
  Schächten) und die ihm **freigegebenen**; der **Master sieht alles**. Ändern, Labels, Löschen,
  Bezeichnung auf dem Datenträger ändern und Freigeben darf nur der Besitzer (oder der Master) –
  freigegebene Platten sind für andere immer nur lesbar (403). Fremde Platten erscheinen weder in
  Listen noch per ID (404).
  **Umstieg:** Alle **bestehenden Platten sind herrenlos** und nur für den Master sichtbar. Beim
  ersten Anmelden erscheint unter *Verwaltung* der Abschnitt „Herrenlose Platten“: dort übergibst
  du sie samt Labels einem Benutzer (oder einzeln auf der Plattenseite). Meldet ein Client eine
  herrenlose Platte, gehört sie sofort ihm.
- **Labels gehören dem Benutzer**, Namen sind je Besitzer eindeutig (zwei Benutzer dürfen beide
  „Filme“ haben) und fremde Labels lassen sich weder sehen noch ändern oder anheften. Auch die
  **Schachtzuordnung** ist je Benutzer, ebenso **Aufträge** an Agenten und **Rechnernamen**
  (der erste meldende Benutzer besitzt einen Namen; gleiche Namen anderer Benutzer werden
  verworfen – bei Kollision `host_name` in der Agent-Konfiguration ändern).
- **Agenten weisen sich mit dem Token ihres Clients aus** (Phase 2 der Mehrbenutzer-Umstellung).
  Der gemeinsame `DISKATLAS_API_TOKEN` des Servers entfällt: `/api/v1/ingest/*` akzeptiert nur noch
  Client-Tokens (keine Browser-Sitzung), und die übrige API akzeptiert sie als Alternative zur
  Anmeldung. Der Container verlangt nur noch `DISKATLAS_PASSWORD`; die Variable
  `DISKATLAS_API_TOKEN` wird vom Server ignoriert (der Agent liest sie weiter als sein Token), ein
  alter Eintrag `[server] api_token` in der Konfigurationsdatei wird mit Warnung übergangen.
  **Umstieg:** als „Master“ anmelden, unter *Konto* je Rechner einen Client anlegen und dessen Token
  als `api_token` im Agenten eintragen (Tray-Fenster: Feld „Client-Token“). Bis dahin melden sich
  die Agenten mit „Client-Token abgelehnt“. Ohne Anmeldung (lokal) bleibt der Ingest offen.

### Hinzugefügt
- **Freigaben je Platte**: auf der Plattenseite (*Besitz & Freigabe*) gibt der Besitzer sie
  lesend für einzelne Benutzer frei und entzieht sie wieder. `GET /api/v1/users` liefert Namen
  der freigeschalteten Benutzer und ihrer Clients (nie Passwörter oder Tokens) als Auswahl.
- **Übernahmen**: Meldet der Client eines anderen Benutzers eine schon vergebene Platte, wird
  **nichts verändert** (auch nicht SMART oder „angeschlossen“), sondern nur ein Antrag angelegt.
  Der bisherige Besitzer (oder der Master) entscheidet unter *Übernahmen* (Hinweis im Menü). Bei
  Zustimmung wechselt der Besitz; Name, Lagerort, Notizen, Labels, Freigaben und offene Aufträge
  des früheren Besitzers entfallen. Ein abgelehnter Antrag wird 30 Tage nicht neu gestellt. Der
  Agent meldet fremde Platten im Log und indiziert sie nicht.
- **Schutz vor gefälschten Rechnernamen**: Der Ingest verändert nur Platten des eigenen Benutzers
  (Verbindungsstatus, Dateiindex), holt nur eigene Aufträge ab und meldet Ergebnisse nur für
  eigene Aufträge.
- **Benutzerkonten** (Phase 1 der Mehrbenutzer-Umstellung). Die Anmeldung an der Weboberfläche
  läuft jetzt mit **Name und Passwort**. Beim allerersten Start legt `DISKATLAS_PASSWORD` den
  Benutzer **„Master“** an (danach gilt sein Passwort in der Datenbank, die Variable wird nicht
  mehr ausgewertet – bestehende Installationen melden sich also mit „Master“ und dem bisherigen
  Passwort an). Neue Benutzer stellen unter `/register` einen **Antrag** (Name, Passwort, optionale
  Nachricht); der Master schaltet sie unter **Verwaltung** frei oder lehnt ab (Antrag wird
  gelöscht). Bis zur Freischaltung ist keine Anmeldung möglich. Namen sind ohne Beachtung der
  Groß-/Kleinschreibung eindeutig; Passwörter mindestens 10 Zeichen, PBKDF2-SHA256 mit Salt (nur
  Standardbibliothek). Registrierungen werden je Adresse gebremst wie Anmeldeversuche.
- **Konto-Seite** (`/account`): Passwort ändern (meldet die anderen Sitzungen des Benutzers ab) und
  **Clients** verwalten. Ein Client steht für ein Agent-Programm auf einem Rechner und bekommt ein
  eigenes Token, das nur beim Anlegen im Klartext erscheint (gespeichert wird nur der Hash). Ein
  Client-Token authentifiziert – wie bisher der globale Token – Skripte an der übrigen API, und
  zwar als sein Besitzer.
- Neue Tabellen `users` und `clients` (Migration `0004`). Ohne Passwort (lokaler Betrieb, Tray-
  Programm „Nur dieser PC“) bleibt alles offen, Benutzerseiten sind dort nicht vorhanden.

### Geändert
- **README auf Englisch** (`README.md`), deutsche Fassung in `README.de.md`; beide mit
  Sprachumschaltung. Veraltete Stellen korrigiert (Platzhalter-URL beim `git clone`, Hinweis „kein
  Login“ aus Version 0.1, Start des Containers mit Passwort und Token, Befehl `diskatlas agent`).
- `docs/CODE_SIGNING.md` vollständig englisch mit deutscher Kurzfassung.
- README und Release-Seiten nennen die Code-Signatur über SignPath (Voraussetzung für den Antrag
  bei der SignPath Foundation).
- Doku: Abschnitt *Datenbank* in beiden READMEs (SQLite überall, optional PostgreSQL) und
  Anleitung *Lokale Daten übernehmen* in docs/UNRAID.md (Export per `diskatlas db copy`,
  Übertragung, Rechte 99:100); Sicherungshinweis zu `-wal`/`-shm`.

### Behoben
- **Datenverlust bei der Migration auf SQLite verhindert.** Für manche Änderungen baut SQLite eine
  Tabelle neu auf; bei aktivem Fremdschlüsselschutz löschte das per `ON DELETE CASCADE` alle
  abhängigen Zeilen (Volumes, Dateiindex, SMART-Verlauf, Labels-Zuordnung). Die Migration schaltet
  den Schutz jetzt währenddessen ab und danach wieder ein; ein Test mit Daten in allen Tabellen
  sichert das ab. (Aufgefallen beim Test von `0005` mit einer Kopie der echten Datenbank.)
- Unraid zeigte beim Container ein Fragezeichen statt des Programmsymbols: Die Vorlage
  `deploy/unraid/diskatlas.xml` hat jetzt ein `<Icon>`, das Docker-Image zusätzlich die Labels
  `net.unraid.docker.icon`/`webui`. Image-Lizenz-Label auf `MIT` gesetzt.

## [0.4.0] - 2026-09-26

### Hinzugefügt
- **Agent als Tray-Programm** (`diskatlas-tray`, als fertige Datei `DiskAtlas-Agent.exe` bzw.
  `diskatlas-agent`): Symbol im Systembereich mit farbigem Statuspunkt (grün verbunden, gelb
  wartend/nicht eingerichtet, rot Server nicht erreichbar oder Token abgelehnt), Menü mit Status,
  *Einstellungen …*, *Dashboard öffnen* und *Beenden*. Das Einstellungsfenster zeigt den
  Verbindungsstatus live (Server, Rechner, letzte Antwort, Anzahl Datenträger) und bearbeitet die
  `[agent]`-Optionen der `config.toml` (Server-Adresse, API-Token, Rechnername, Dateiindex,
  Auto-Einhängen, Intervalle, smartctl). *Verbindung testen* prüft Erreichbarkeit und Token getrennt.
  Nach dem Speichern startet der Agent mit den neuen Werten neu (kein Programmneustart nötig); die
  vorige Datei bleibt als `config.toml.bak` erhalten. Beim ersten Start ohne Server-Adresse öffnet
  sich das Fenster von selbst. Option *Beim Anmelden automatisch starten* (Linux: XDG-Autostart,
  Windows: `HKCU\…\Run`). Nur eine Instanz; Log in `agent-tray.log` im Datenverzeichnis.
- PyInstaller-Bauanleitung `packaging/diskatlas-agent.spec` und GitHub-Actions-Workflow
  `agent.yml`: baut die Programme für Windows (x64) und Linux (x86_64, Ubuntu 24.04/Mint 22) und
  hängt sie bei Versions-Tags an das Release.
- Neue optionale Abhängigkeitsgruppe `tray` (pystray, Pillow, pywebview).
- **Lokaler Betrieb im Agent-Programm**: Im Einstellungsfenster wählbar zwischen *Mit
  DiskAtlas-Server verbinden* und *Nur dieser PC*. Lokal startet das Programm Weboberfläche und
  SQLite-Datenbank selbst (`http://127.0.0.1:8765`, *Dashboard öffnen*); Status „Läuft lokal“.
  Ohne Konfigurationsdatei gilt das Programm als nicht eingerichtet und fragt nach der Betriebsart.
- Die Windows-Datei bringt **`smartctl.exe`** (smartmontools 7.5, GPL v2) mit; genutzt, wenn
  kein installiertes smartctl gefunden wird. Lizenztext und Herkunft liegen bei und sind im
  Einstellungsfenster verlinkt, der Quellcode wird bei jedem Release mitveröffentlicht
  (`packaging/fetch_smartctl.py` lädt und prüft beides per SHA-256).
- Einstellungsfenster weist unter Windows darauf hin, wenn SMART mangels Administratorrechten
  nicht lesbar ist; neue Anleitung [docs/AGENT.md](AGENT.md) (Betriebsarten, geplante Aufgabe
  mit Adminrechten, SmartScreen, Protokolle).
- Tray-Menü *Protokolle anzeigen*; das Einstellungsfenster schreibt eigene Protokolle
  (`agent-settings.log`), und das Tray meldet per Benachrichtigung, wenn es sich nicht öffnen lässt.
- **MIT-Lizenz** (`LICENSE`); Windows-Datei mit Metadaten (Produkt, Version, Copyright).
- Signatur der Windows-Datei über **SignPath** vorbereitet: Schritt im Build (nur Versions-Tags,
  aktiv sobald die Zugangsdaten hinterlegt sind), Richtlinie [docs/CODE_SIGNING.md](CODE_SIGNING.md),
  Artefakt-Konfiguration `packaging/signpath/`. Anleitung zum Entfernen in docs/AGENT.md.
- Build: GitHub-Release bekommt den CHANGELOG-Abschnitt der Version als Text
  (`scripts/release_notes.py`).
- Build: Starttest unter Windows (lokale Oberfläche muss antworten, Einstellungsfenster offen
  bleiben; Protokolle im Build-Log, Bildschirmfoto als Artefakt).

### Behoben
- Lokale Weboberfläche startete im Windows-Programm ohne Konsole nicht (uvicorn richtete eigenes
  Logging auf das fehlende `stdout` ein); sie protokolliert jetzt in die Datei des Programms.
- Windows: Einstellungsfenster (und `diskatlas-gui`) stürzten beim Öffnen ab, weil WinForms als
  Fenstersymbol nur `.ico` akzeptiert (.NET-Fehler `0xE0434352` ohne Meldung). Das Symbol wird
  jetzt einmalig als `.ico` erzeugt.

### Geändert
- **Neues Programmsymbol** (Festplatten-Glyphe), alle Dateien aus einer Quelle
  `packaging/icons/hard-disk.svg` per `scripts/build_icons.py` (Inkscape) erzeugt: App-Symbol weiß
  auf Akzentblau (Browser, iPhone, Web-App inkl. eigener „maskable“-Variante, Windows-ICO mit
  jeder Größe einzeln gerendert, kleine Größen mit größerer Glyphe), PNG-Favicon als Rückfall.
- **Tray-Symbol einfarbig wie die Systemsymbole** (Linux im Cinnamon-Grauton und sichtbar so groß
  wie die 16-px-Systemsymbole, Windows weiß bzw. dunkel) mit Statuspunkt unten rechts; unter Windows passend zur Taskleiste hell/dunkel (auch
  beim Umschalten) und in exakt der Systemgröße (DPI-bewusst, keine Unschärfe durch Skalieren).
  Symbol von Streamline (CC BY 4.0), Nachweis in [THIRD_PARTY.md](../THIRD_PARTY.md).
  Neue Option `[agent] tray_icon_color` (`auto`/`light`/`dark`), im Einstellungsfenster unter
  *Erweitert*. Autostart-Eintrag unter Linux zeigt jetzt das Programmsymbol.
- Linux-Programmdatei nutzt GTK, AppIndicator und WebKit des Systems statt eigener Kopien:
  **ca. 18 statt 55–70 MB**, und die Bibliotheken passen sicher zusammen (vorher: eigenes GTK,
  aber System-WebKit). Unnötige Pakete (pygments, rich, cryptography, greenlet …) ausgeschlossen.
- Der Start der lokalen Weboberfläche ist nach `runtime.start_local_server` gewandert
  (gemeinsam für `diskatlas-gui` und Tray).

## [0.3.0] - 2026-09-26

### Hinzugefügt
- **iPhone-Web-App:** installierbar über „Zum Home-Bildschirm“ (Manifest, Icons, Apple-Metadaten).
  Neue Seite **Scannen** (`/scan`): Kamera-Barcode-Scanner mit lokal ausgelieferter ZXing-Bibliothek
  (Apache-2.0, kein Internet/CDN nötig; Code128, Code39, DataMatrix, QR u. a.) und Handeingabe.
  Der Treffer zeigt die Platte und ihren Ort: „Steckt in Schacht N“, „Angeschlossen an …“ oder bei
  abgesteckten Platten der **Lagerort**. Der Lagerort lässt sich direkt am Handy eintragen
  (`PATCH /api/v1/disks/{id}`, Detailseite, Suche; sichtbar im Dashboard bei Offline-Platten).
  Abgleich über Seriennummer oder WWN, tolerant gegenüber Trennzeichen, Etikett-Zusatztext und
  Prüfziffern (`GET /api/v1/lookup?code=`). Die Kamera braucht HTTPS (Anleitung: `docs/UNRAID.md`).
- Neue Spalte `disks.location` (Migration 0003).
- Server-Paket für Unraid/Docker: `docker-compose.yml` verlangt Passwort und Token,
  Unraid-Vorlage `deploy/unraid/diskatlas.xml`, GitHub-Actions-Workflow, der das Image bei
  `v*`-Tags nach `ghcr.io/realcommerzpunk/diskatlas` veröffentlicht, systemd-User-Dienst für den
  Agenten (`deploy/linux/diskatlas-agent.service`) und die Anleitung `docs/UNRAID.md`
  (Container, Tailscale-HTTPS, Agent, Schächte, Update, Sicherung).

### Behoben
- Tests hängen nicht mehr von der lokalen Laufwerksdatenbank `drivedb.h` (smartmontools) ab; auf
  den CI-Rechnern fehlt sie, dort schlug `test_catalog` fehl. Die CI läuft jetzt auch auf
  `feature/**`- und `fix/**`-Branches.
- Ein ohne Testpfad gestarteter Server (`diskatlas serve`) stürzte beim Umbau ab
  (`default_bays_path` fehlte); durch Regressionstest abgesichert.

### Sicherheit
- **Anmeldung:** Die Weboberfläche und die API sind jetzt per Passwort geschützt
  (`DISKATLAS_PASSWORD` bzw. `[server] password`, Anmeldeseite `/login`, signiertes
  HttpOnly-Cookie, 30 Tage, Abmelden in der Kopfzeile; Passwortwechsel meldet alle ab;
  Fehlversuche werden gebremst). Agenten nutzen weiter das API-Token (`/api/v1/ingest/*`),
  dasselbe Token darf Skripte für die übrige API authentifizieren.
- Ein Server, der nicht nur lokal lauscht (`host` ≠ 127.0.0.1), startet **nur noch mit Passwort und
  API-Token** – sonst bricht er mit einer verständlichen Meldung ab (Ausnahme:
  `allow_insecure = true`). Lokaler Betrieb (GUI, `run` auf Loopback) bleibt ohne Passwort möglich.
- Das GUI-Fenster speichert die Sitzung dauerhaft (Anmeldung am Server nur einmal nötig).

### Geändert
- **Architektur Agent ↔ Server:** Alles, was einen Rechner betrifft, läuft im Agenten; der Server
  (Docker/Unraid) hält nur Weboberfläche, API und Datenbank.
  - Schachtbelegung: Der Agent meldet beim Heartbeat die SATA-Ports (`ports_info`); der Server
    speichert sie je Rechner (Tabelle `host_states`) und zeigt die Schächte daraus – ohne selbst
    auf sysfs zuzugreifen. Die Zuordnung Port → Schacht liegt jetzt in der Datenbank
    (Tabelle `settings`); eine vorhandene lokale `bays.json` wird einmalig übernommen.
  - Umbenennen der Bezeichnung ist jetzt ein **Auftrag** an den Agenten (Tabelle `commands`,
    `GET /api/v1/ingest/commands`, `POST …/commands/{id}/result`). Der Agent prüft den Auftrag
    gegen seinen eigenen Festplattenstand, ignoriert vom Server mitgeschickte Gerätepfade und
    meldet das Ergebnis zurück; die Festplattendetails zeigen den Status (wartet/läuft/fertig).
    Der Server führt nie selbst etwas auf Platten aus. Auch im Betrieb ohne Docker (`run`) läuft
    das über denselben Weg.
  - Neuer Befehl `diskatlas agent` (Agent für den Betrieb mit zentralem Server).
- Schema-Migration 0003: Tabellen `host_states`, `settings`, `commands`; Spalte `disks.location`
  (Lagerort, für die geplante iPhone-App).

## [0.2.0] - 2026-09-26

### Hinzugefügt
- Hersteller und Verkaufsbezeichnung (z. B. „Seagate IronWolf“, „WD Red“, „WD Red Pro“) werden
  aus der Modellnummer ermittelt und in der Datenbank gespeichert (neue Spalte
  `disks.product_line`, Migration 0002; `vendor` wird gefüllt, soweit das Betriebssystem
  keinen meldet). Quelle: `model_family` aus smartctl, sonst die Laufwerksdatenbank
  `drivedb.h` von smartmontools (lokal, kein Download), dazu eine Präfix-Tabelle für den
  Hersteller. Controller-Familien („SandForce Driven SSDs“) zählen nicht als Verkaufsbezeichnung.
  Bereits erfasste Platten werden beim Start nachgetragen. Anzeige im Dashboard, in den
  Schachtzeilen und in den Details; auch in Suche, Gruppierung (Hersteller, Serie) und API.
- Linux: Angeschlossene, nicht eingehängte Dateisysteme (ntfs, exfat, vfat, ext2/3/4, btrfs,
  xfs, f2fs; keine Systemvolumes) hängt der Agent selbst ein (`auto_mount = true`, udisks2 wie
  der Dateimanager, ohne sudo), damit Belegung und Dateien erfasst werden. Ein Fehlversuch
  wird höchstens alle 10 Minuten wiederholt.
- Umbenennen der Dateisystem-Bezeichnung hängt das Volume bei Bedarf selbst aus und danach
  wieder ein (NTFS/exFAT immer, andere erst nach direktem Versuch). Vorher fragt die Oberfläche
  ausdrücklich nach. Ein Sperr-Marker verhindert, dass der Agent es dazwischen wieder einhängt;
  scheitert das Umbenennen, wird trotzdem wieder eingehängt.
- Dashboard: Bei angeschlossenen Platten mit nicht eingehängtem Dateisystem steht in der Spalte
  „Belegung“ jetzt „nicht eingehängt“ statt „unbekannt“ (die Belegung ist nur bei eingehängtem
  Dateisystem messbar); Tooltip erklärt das.
- Dashboard: Filter „Dateisystem“ (inkl. „kein Dateisystem“) und „Belegung bekannt/unbekannt“,
  Sortierung und Gruppierung nach Dateisystem, neue Spalte „Dateisystem“; die Freitextsuche
  findet auch Dateisysteme. So lassen sich Platten mit unbekannter Belegung gezielt finden.
  Auch in `GET /api/v1/disks` (`fs`, `usage`).
- Wird eine Partition neu formatiert (gleiche Partition, neue Dateisystem-UUID), verwirft
  DiskAtlas den alten Dateiindex und die alte Belegung sofort, statt sie bis zum nächsten
  Einhängen anzuzeigen.
- Kennzahl „Kapazität“ zeigt zusätzlich „unbekannt“: die Größe von Platten ohne bekannte
  Belegung (nie eingehängt, ohne Partition). Damit gilt belegt + frei + unbekannt ≈ Kapazität;
  bisher fehlte dieser Teil scheinbar in der Summe (auch `unknown` in `/api/v1/stats`).
- Neues Programm-Icon (schwarz-weiße Festplatte: Gehäuse, Teller, Lesearm, SATA-Kontakte) für GUI-Fenster, Startmenü,
  Windows-`.ico`, Browser-Tab und Kopfzeile der Weboberfläche; Quelle
  `packaging/icons/diskatlas.svg`, erzeugt mit `python scripts/build_icons.py`.
- Schächte: Einstellung „Schacht 1 liegt unten“ im Assistenten (Anzeige dann von 4 nach 1).
- Dashboard: Haken „Systemplatten ausblenden“ (Systemdatenträger ignorieren) (Standard: an, wird im Browser/Fenster
  gemerkt). Festplatten mit dem Label „System“ verschwinden dann aus Dashboard, Kennzahlen,
  Dateisuche und Doublettenprüfung. Die API und die Detailseite bleiben vollständig; der
  Warnbanner „nicht abziehen“ gilt weiterhin für alle Platten.
- Hot-Swap-Schächte: die vier 3,5"-Einschübe (die Zeile selbst ist der schwarze Einschub, vorn
  eine Kappe mit Federhebel, Nummer und Status-LED) stehen als die
  ersten vier Einträge der Festplattenliste, unabhängig von Filter, Sortierung und
  Gruppierung, und sind optisch als Schächte erkennbar. Sie zeigen, ob und welche Platte
  steckt (LED: Gesundheit; pulsiert während der Indizierung mit Hinweis „nicht abziehen“).
  Platten in Schächten erscheinen nicht zusätzlich weiter unten. Die Zuordnung SATA-Port →
  Schacht wird einmalig über den Assistenten „Schächte einrichten“ (`/bays/setup`) erkannt
  (Platte ziehen und wieder einstecken) und in `bays.json` im Datenverzeichnis gespeichert.
  Nur Linux mit SATA; sonst entfallen die Schachtzeilen.
- Jede Festplattenzeile beginnt mit einer schmalen Spalte (Status-Punkt), damit die Namen von
  Schacht- und normalen Zeilen bündig untereinander stehen.
- Dashboard kompakter: schmale Kennzahlenzeile, Filter, Sortierung und der Haken
  „Systemplatten ausblenden“ in einer Zeile, Tabelle über die volle Breite mit engeren Zeilen.
- Datenänderungen werden erkannt: ändert sich der belegte Platz eines eingehängten Volumes und
  bleibt danach 30 s stabil (`change_settle_seconds`), wird der Dateiindex neu aufgebaut –
  z. B. nach dem Verschieben oder Kopieren von Daten. Bisher erst bei Neueinstecken oder
  nach 24 h. Verschieben innerhalb derselben Platte ändert die Belegung nicht und wird
  weiterhin erst beim regulären Neuindex (24 h) sichtbar.
- Dateisystem-Bezeichnung (die im Dateimanager angezeigte) lässt sich in den Festplattendetails
  ändern (Linux: udisks2/polkit, Windows: `Set-Volume`). Nur lokal und nur bei Server auf
  Loopback; Länge und Zeichen werden je Dateisystem geprüft.
- Festplattendetails erklären bei „Warnung“/„Kritisch“ den Auslöser im Klartext (z. B.
  fehlgeschlagener Selbsttest mit Betriebsstunde und Sektor, wiederzugewiesene Sektoren,
  NVMe-Verschleiß).
- Warnbanner auf jeder Seite, solange eine angeschlossene Festplatte indiziert wird („bitte nicht
  abziehen“, mit Zwischenstand); dazu `GET /api/v1/activity`.
- Doublettenprüfung (Menü „Doubletten“, API `/api/v1/duplicates/files` und `/folders`) auf Basis
  des Dateiindex, ohne Zugriff auf die Platten und auch für abgesteckte Festplatten:
  - **Dateien:** gleicher Name (ohne Groß-/Kleinschreibung) und gleiche Größe, sortiert nach
    vermeidbarem Speicherplatz; Filter nach Endung und Mindestgröße.
  - **Ordner:** identischer Inhalt (gleiche relative Pfade und Größen im ganzen Unterbaum),
    unabhängig vom Ordnernamen; Unterordner bereits gemeldeter Doubletten werden ausgeblendet,
    versteckte Ordner (`.xyz`) standardmäßig ebenfalls.

### Behoben
- Automatische Aktualisierung des Dashboards blockierte sich selbst: Auswahllisten ohne
  ausdrücklich markierten Eintrag galten immer als „vom Benutzer geändert“, sodass nie neu
  geladen wurde. Jetzt blockieren nur echte Eingaben; zusätzlich wird die Schachtbelegung
  geprüft (alle 3 s), sodass Ab-/Einstecken sofort sichtbar wird.
- Dashboard und Festplattendetails aktualisieren sich selbst (alle 5 s), wenn eine Festplatte
  ein-/abgesteckt wird oder sich Gesundheit, Belegung oder Dateianzahl ändern; bisher musste
  die Seite von Hand neu geladen werden. Die Live-Aktualisierung wartet nur bei tatsächlich
  geänderten Formularfeldern (das automatisch fokussierte Suchfeld blockiert sie nicht);
  statische Dateien werden per ETag revalidiert, damit die GUI kein altes `app.js` behält.
- Dateisuche: `*` und `?` werden als Platzhalter behandelt (z. B. `*.mkv`); bisher wurden
  sie wörtlich gesucht und lieferten keine Treffer.
- Server startet auch in venvs mit Zugriff auf System-Pakete, in denen ein veraltetes
  `websockets` das installierte verdeckt (WebSockets sind für uvicorn deaktiviert).

## [0.1.0] - 2026-09-23

### Hinzugefügt
- Festplattenerkennung unter Linux (`lsblk`) und Windows (PowerShell/Storage-Modul) mit
  plattformübergreifend stabiler Identität (Seriennummer, WWN, GPT-Partitions-GUID).
- SMART-Auswertung über `smartctl --json` (SATA/ATA und NVMe) mit Gesundheitsbewertung
  (Gut / Warnung / Kritisch / Unbekannt), Temperatur, Betriebsstunden, Sektorzählern und
  Verlauf; automatischer Versuch mit `sudo -n` und `-d sat` für USB-Gehäuse.
- Erfassung von Volumes: Datenträgerbezeichnung, Dateisystem, Größe, belegter/freier Speicher.
- Dateiindex je Volume (Pfad, Größe, Änderungsdatum) mit atomarem Austausch bei Neuindizierung.
- Hot-Plug-Überwachung: neue, entfernte und neu eingehängte Festplatten werden erkannt;
  periodische Auffrischung von SMART (60 min) und Dateiindex (24 h).
- Offline-Übersicht: Festplatten, Volumes und Dateien bleiben nach dem Abstecken erhalten.
- Eigene Labels mit Kategorie und Farbe, Anzeigename und Notizen je Festplatte.
- Web-Dashboard mit Kennzahlen, Suche, Filter, Gruppierung (Gesundheit, Verbindung, Label,
  Label-Kategorie, Rechner, Anschluss, Typ) und Sortierung; Detailseite je Festplatte;
  Dateisuche über alle Festplatten; Label-Verwaltung; helles und dunkles Farbschema.
- REST-API unter `/api/v1` inkl. OpenAPI-Dokumentation (`/docs`) und Ingest-Endpunkten
  für entfernte Agenten (optional per Bearer-Token geschützt).
- Agent kann direkt in die Datenbank oder per HTTP an einen zentralen Server schreiben.
- SQLite als Standard, PostgreSQL optional; Schema-Migrationen mit Alembic;
  `diskatlas db copy` zum Umzug des Datenbestands.
- Kommandozeile: `run`, `serve`, `watch`, `scan`, `disks`, `config`, `db upgrade`, `db copy`.
- Dockerfile und `docker-compose.yml` für den Serverbetrieb (z. B. Unraid).
- systemd-User-Dienst (Linux), Autostart-Skript (Windows), sudoers-Hilfsskript für smartctl.
- GitHub-Actions-CI (Linux + Windows, Python 3.11–3.13, Ruff, Pytest, Docker-Build).

[Unreleased]: https://github.com/OWNER/diskatlas/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/OWNER/diskatlas/releases/tag/v0.1.0

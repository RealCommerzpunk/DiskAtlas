# DiskAtlas – Projektbeschreibung

> **Lebendes Dokument.** Diese Datei beschreibt Ziel, Architektur, Entscheidungen und Stand des
> Projekts. Sie wird bei **jeder** fachlichen oder architektonischen Änderung mitgepflegt
> (siehe [Pflegeregeln](#10-pflegeregeln)). Änderungen im Detail stehen im
> [CHANGELOG](docs/CHANGELOG.md).

| | |
|---|---|
| **Aktuelle Version** | 0.10.4 (siehe `src/diskatlas/__init__.py`) |
| **Status** | Server auf Unraid (Docker) im Einsatz; Agent-Programm für Linux und Windows (lokal oder mit Server), Windows-Signatur über SignPath in Vorbereitung; Mehrbenutzer (Benutzer, Clients, Besitz, Freigaben) seit 0.5.0; Dateibrowser und „Datei anfordern“ (lokal und über verschlüsselten Relay) seit 0.7.0; Löschprotokolle, Label „leer“, Export seit 0.8.0; Altbestand-Import seit 0.9.0; iPhone-Scanner-App (installierbar, Modi Info und Suchen) seit 0.10.0. Reihenfolge der weiteren Arbeit: [docs/ROADMAP.md](docs/ROADMAP.md) |
| **Zuletzt aktualisiert** | 2026-11-30 |

---

## 1. Ziel und Vision

DiskAtlas ist ein **Inventar für Festplatten**. Jede Festplatte, die an einem Rechner hängt
oder im laufenden Betrieb angesteckt wird, wird automatisch erfasst:

- Datenträgerbezeichnung(en), Seriennummer, Modell, Größe, Anschluss, HDD/SSD
- SMART-Gesundheitszustand inkl. Temperatur, Betriebsstunden und kritischer Zähler
- belegter und freier Speicherplatz je Volume
- ein vollständiger **Dateiindex** (Pfad, Größe, Änderungsdatum)

Die Daten landen in einer Datenbank und bleiben **auch dann verfügbar, wenn die Festplatte nicht
mehr angeschlossen ist**. Über ein Web-Dashboard kann man suchen („Auf welcher Platte liegt
*Interstellar*?“), filtern, gruppieren und sortieren sowie eigene Labels/Kategorien anheften
(„Standort: Keller“, „Inhalt: Filme“, „Status: Backup“).

**Ausbaupfad der Datenhaltung:**

1. **Heute:** lokale SQLite-Datei, Agent und Dashboard auf demselben Rechner.
2. **Nächster Schritt:** zentraler DiskAtlas-Server im Docker-Container auf dem Unraid
   (SQLite oder PostgreSQL); Agenten auf Linux-/Windows-Rechnern senden per HTTP dorthin.
3. **Später:** Betrieb in der Cloud (gleicher Container, PostgreSQL als Managed Service,
   Authentifizierung für das Dashboard).

## 2. Funktionsumfang

| Bereich | Funktion | Stand |
|---|---|---|
| Erkennung | Festplatten & Volumes unter Linux (`lsblk`) | ✅ 0.1.0 |
| Erkennung | Festplatten & Volumes unter Windows (PowerShell `Get-Disk`/`Get-Partition`/`Get-Volume`) | ✅ 0.1.0 (nur mit Testdaten geprüft) |
| Erkennung | Hot-Plug per Polling (Standard 5 s), Reaktion auf Ein-/Aushängen | ✅ 0.1.0 |
| SMART | `smartctl --json`, SATA/ATA + NVMe, Bewertung + Verlauf | ✅ 0.1.0 |
| Belegung | Größe, belegt, frei je Volume; letzter Wert bleibt offline erhalten | ✅ 0.1.0 |
| Dateiindex | rekursiv, ohne Symlinks/fremde Dateisysteme, Ausschlussmuster | ✅ 0.1.0 |
| Labels | Name, Kategorie, Farbe; beliebig viele je Festplatte | ✅ 0.1.0 |
| Eigene Angaben | Anzeigename, Notizen | ✅ 0.1.0 |
| Dashboard | Kennzahlen, Suche, Filter, Gruppierung, Sortierung, Detailseite | ✅ 0.1.0 |
| Dateisuche | über alle (auch offline) Festplatten, Endung, Größe, Label | ✅ 0.1.0 |
| Dateibrowser | Ordner durchklicken (Ordnerindex), Checkboxen je Datei/Ordner (Suche und Browser) | ✅ 0.7.0 |
| Datei anfordern | Kopierberechtigung je Freigabe (nie/nachfragen/immer), Anfragen mit Zustandsmaschine und Zustimmung des Besitzers; Ausführung durch den Agenten (`agent/transfer.py`, `agent/safepath.py`, nur mit `allow_transfer`): lokal und über den verschlüsselten, seriellen Relay (`services/relay.py`, `agent/relaycrypto.py`); Schalter `copy_enabled` | ✅ 0.7.0 (im echten Betrieb noch zu prüfen, Roadmap M1) |
| iPhone-App (PWA) | Vollbild-Scanner (BarcodeDetector, sonst ZXing lokal) mit Modi *Info* (Markierung im Bild + Karte: Ort, Gesundheit, Labels, Lagerort) und *Suchen* (gewählte Platte grün „GEFUNDEN“, andere rot); Plattenverzeichnis auf dem Gerät (`/api/v1/scan/index`), Service Worker für die App-Dateien, Direktlink `/scan?code=…` | ✅ 0.3.0, neu gestaltet 0.10.0 |
| Hersteller/Serie | Hersteller und Verkaufsbezeichnung aus Modellnummer (smartctl-Familie, `drivedb.h`), gespeichert in `disks` | ✅ 0.2.0 |
| Dateisystem-Filter | Dashboard filtert/sortiert/gruppiert nach Dateisystem, Belegung bekannt/unbekannt | ✅ 0.2.0 |
| Auto-Einhängen | Linux: nicht eingehängte Dateisysteme selbst einhängen (`auto_mount`, udisks2), damit Belegung/Index möglich sind | ✅ 0.2.0 |
| Systemdatenträger ausblenden | Haken im Dashboard (Standard an), blendet Platten mit Label „System“ in UI-Listen und Suchen aus | ✅ 0.2.0 |
| Hot-Swap-Schächte | 4 grafische Einschübe als erste Zeilen der Festplattenliste, Port→Schacht per Assistent, Linux/SATA | ✅ 0.2.0 |
| Änderungserkennung | Neuindex bei deutlich geänderter Belegung (≥ 50 MB, `change_min_bytes`) + 30 s Ruhe, höchstens alle 10 min; Systemvolumes nie | ✅ 0.2.0 (Schwellen: 0.5.1) |
| Neu scannen | Knopf auf der Plattenseite, Auftrag an den Agenten der Platte (`rescan`) | ✅ 0.8.0 |
| Volume umbenennen | Dateisystem-Label aus der GUI ändern (Linux udisks2/polkit, dabei bei Bedarf aus-/einhängen; Windows `Set-Volume`), nur lokal | ✅ 0.2.0 |
| Indizierungs-Warnbanner | „nicht abziehen“ mit Zwischenstand auf jeder Seite (`/api/v1/activity`) | ✅ 0.2.0 |
| Doubletten | Dateien (Name+Größe) und Ordner (identischer Inhalt) aus dem Index, ohne Prüfsummen | ✅ 0.2.0 |
| API | REST `/api/v1`, OpenAPI unter `/docs` | ✅ 0.1.0 |
| Verteilt | Agent → HTTP-Ingest → zentraler Server; jeder Client mit eigenem Token | ✅ 0.1.0 (Client-Tokens: 0.5.0) |
| Datenbank | SQLite, PostgreSQL, Migrationen (Alembic), `db copy`; `db import` / Verwaltung: Altbestand einer anderen DiskAtlas-DB einfügen (`tools/importer.py`) | ✅ 0.1.0 (Import: 0.9.0) |
| Betrieb | Docker/Compose, systemd-Dienst, Windows-Autostart | ✅ 0.1.0 |
| Agent-Programm | Tray-Symbol mit Verbindungsstatus, Einstellungsfenster (config.toml), Autostart; Betriebsart „Server“ oder „nur dieser PC“ (Oberfläche + DB im Programm); fertige Datei für Windows (mit smartctl.exe) und Linux (PyInstaller, GitHub Actions) | ✅ 0.4.0 |
| Benutzer | Benutzerkonten mit Freischaltung durch den Admin (Antrag unter `/register`), Anmeldung mit Name + Passwort, pro Benutzer beliebig viele Clients mit eigenem Token (Konto-Seite) | ✅ 0.5.0 |
| Client-Bezug | „Zuletzt an Client“ je Platte; Filter/Suche/Gruppierung nach Client für Platten und Dateien | ✅ 0.6.0 |
| Schächte je Client | Anzahl und Port-Zuordnung je Client (Assistent), Haken „Keine Wechselschächte“, Schachtblock je Client im Dashboard | ✅ 0.6.0 |
| Berechtigungen | Platten gehören einem Benutzer; Schreiben nur für den Besitzer (und Admin), Lesen per Freigabe je Platte; Besitzwechsel nur mit Zustimmung des Besitzers; Ingest mit Client-Token; Labels, Schächte, Aufträge je Benutzer | ✅ 0.5.0 |
| Leere Platten | Automatisches Label für komplett leere Platten, Name je Benutzer einstellbar (Standard „leer“, Seite *Labels*), `services/emptylabel.py` | ✅ 0.8.0 |
| Löschprotokolle | PDF (z. B. nwipe) an die Platte hängen, mehrere je Platte, Download mit Rechteprüfung (`services/attachments.py`, `web/protocols.py`); Sammel-Upload mit Zuordnung per Seriennummer im PDF-Text (`services/pdftext.py`, pypdf) | ✅ 0.8.0; Methode/Ergebnis auslesen ⏳ (Roadmap M2.3) |
| Suche | Volltext-Index (SQLite FTS5 / PostgreSQL `tsvector`) für sehr große Indizes | ⏳ geplant |
| Auswertung | Diagramme (Belegung/Temperatur über Zeit), Duplikatsuche | ⏳ geplant |
| Export | CSV/JSON-Export von Festplatten und Dateilisten (`web/export.py`, gestreamt) | ✅ 0.8.0 |
| Benachrichtigung | Warnung bei SMART-Verschlechterung (E-Mail/Push) | 💡 Idee |

## 3. Architektur

```
  Rechner A (Linux Mint)                  Rechner B (Windows)
 ┌───────────────────────────┐           ┌───────────────────────────┐
 │ Agent                     │           │ Agent                     │
 │  probe/linux  (lsblk)     │           │  probe/windows (PowerShell)│
 │  probe/smart  (smartctl)  │           │  probe/smart  (smartctl)  │
 │  probe/files  (scandir)   │           │  probe/files  (scandir)   │
 │        │                  │           │        │                  │
 │        ▼  Sink            │           │        ▼  Sink            │
 │  DatabaseSink ──┐         │           │  HttpSink ───────────┐    │
 └─────────────────┼─────────┘           └──────────────────────┼────┘
                   │                                            │ POST /api/v1/ingest/*
                   ▼                                            ▼
          ┌──────────────────────────────────────────────────────────────┐
          │ services/ingest   (einziger Schreibpfad für Scan-Ergebnisse) │
          │ services/queries  (Lesen, Filter, Gruppen, Suche)            │
          ├──────────────────────────────────────────────────────────────┤
          │ web/  FastAPI: Dashboard (Jinja2) + REST-API + Ingest-API    │
          ├──────────────────────────────────────────────────────────────┤
          │ db/   SQLAlchemy-Modelle + Alembic-Migrationen                │
          │       SQLite (Standard)  |  PostgreSQL (Docker/Cloud)         │
          └──────────────────────────────────────────────────────────────┘
```

**Betriebsarten** (alle aus demselben Paket):

| Befehl | Zweck |
|---|---|
| `diskatlas run` | Desktop-Betrieb: Dashboard + Agent in einem Prozess, lokale DB |
| `diskatlas serve` | nur Server (Dashboard, API, Ingest) – z. B. im Docker-Container |
| `diskatlas watch` | nur Agent – schreibt lokal oder (mit `server_url`) an einen Server |
| `diskatlas scan` | einmaliger Scan aller angeschlossenen Festplatten |

### 3.1 Verzeichnisstruktur

```
src/diskatlas/
  cli.py              Kommandozeile (argparse)
  config.py           Konfiguration: Defaults < TOML < Umgebungsvariablen
  probe/              Hardware-Erkennung, plattformabhängig, ohne Datenbankbezug
    types.py            Austauschformat DiskInfo/VolumeInfo/SmartInfo/FileRecord (Pydantic)
    linux.py            lsblk-Parser
    windows.py          PowerShell-Parser
    smart.py            smartctl-Aufruf + Auswertung
    files.py            Dateiindex (os.scandir)
  agent/
    agent.py            Scan-Ablauf und Hot-Plug-Schleife (Polling + Worker-Thread)
    sinks.py            DatabaseSink / HttpSink
  services/
    ingest.py           Upsert von Festplatten, Heartbeat, Dateiindex-Transaktionen
    queries.py          Dashboard-Statistik, Filter/Sortierung/Gruppierung, Dateisuche
    bays.py             Schachtzuordnung (SATA-Port → Schacht, bays.json) und Belegung
    lookup.py           Platte per Seriennummer/WWN finden, Ort ermitteln (iPhone-Scanner)
    hosts.py / commands.py   Heartbeat und Aufträge je Agent (Server ↔ Agent)
    (probe/catalog.py   Hersteller + Verkaufsbezeichnung aus Modellnummer)
    mounting.py         Ein-/Aushängen über udisksctl, Sperr-Marker gegen Auto-Einhängen
    fslabel.py          Dateisystem-Bezeichnung ändern (udisks2 / Set-Volume), Prüfung je Dateisystem
    duplicates.py       Doublettenprüfung (Dateien: Name+Größe; Ordner: Inhaltssignatur, on the fly)
  db/
    models.py           Datenmodell (SQLAlchemy 2.0)
    migrations/         Alembic (wird beim Start automatisch angewendet)
  web/
    app.py, api.py, views.py, schemas.py, formatting.py, templates/, static/
  tray/               Agent als Tray-Programm
    app.py              Tray-Symbol + Menü (pystray), Einzelinstanz, Neustart bei geänderter Konfiguration
    controller.py       Agent (und lokal: Weboberfläche) im Hintergrund, Status aus den Sink-Aufrufen
    window.py           Einstellungsfenster (pywebview, eigener Prozess)
    settings.py         config.toml lesen/prüfen/schreiben, Verbindungstest
    status.py           Statusdatei zwischen Tray und Fenster
    icon.py, icons/     Tray-Symbol: Glyphen-Masken je Größe, Farbe hell/dunkel, Statuspunkt
    autostart.py        Start bei Anmeldung (XDG-Autostart / Run-Schlüssel)
  tools/dbcopy.py     Umzug zwischen Datenbanken
tests/                pytest; Fixtures mit echten lsblk/smartctl/PowerShell-Ausgaben
deploy/               systemd-Dienst, Windows-Autostart
packaging/            Icons, PyInstaller-Bauanleitung des Agent-Programms, smartctl-Download (fetch_smartctl.py)
docs/                 Anleitungen (Agent, Unraid, Signatur), ROADMAP.md, CHANGELOG.md, CLAUDE.md
                      (Hinweise für KI-Assistenten; CLAUDE.md im Hauptordner bindet sie ein)
scripts/              Versionierung, sudoers-Helfer für smartctl, Symbole erzeugen (build_icons.py)
```

## 4. Datenmodell

| Tabelle | Inhalt | Schlüssel |
|---|---|---|
| `disks` | Hardware-Stammdaten, letzter SMART-Stand, Verbindungsstatus, eigene Angaben, `owner_user_id` (NULL = herrenlos), `last_client_id` (Client, der sie zuletzt meldete), `empty_label_id` (Label, das die Automatik für leere Platten gesetzt hat) | `disk_key` (eindeutig) |
| `host_states` | Heartbeat je Agenten-Rechner: belegte SATA-Ports (Grundlage der Schachtansicht) | `host` |
| `settings` | Einstellungen des Servers (z. B. Schachtzuordnung) | `key` |
| `disk_shares` | Lesefreigabe einer Platte für einen Benutzer, `copy_mode` (`never`/`ask`/`always`) = Kopierberechtigung | (`disk_id`, `viewer_user_id`) |
| `disk_transfer_requests` | Übernahmeantrag (von/an Benutzer, Client, Status `pending`/`approved`/`rejected`) | `id` |
| `clients` (Schächte) | `has_bays`, `bay_count` (1–24), `bay_ports` (JSON: SATA-Port je Schacht), `bay_reverse`; Standard keine Wechselschächte | – |
| `users` | Benutzerkonten: Name (ohne Beachtung der Groß-/Kleinschreibung eindeutig), PBKDF2-Passwort-Hash, `is_master`, `status` (`pending` = Antrag, `active`), `empty_label` (Name des Labels für leere Platten, "" = aus) | `nickname` |
| `clients` | Agent-Installation eines Benutzers, Token nur als SHA-256-Hash, `last_seen`; vom Heartbeat: `transfer_enabled`, `pubkey`, `agent_version`, `agent_platform` | (`user_id`, `nickname`), `token_hash` |
| `commands` | Aufträge Server → Agent (`rename_label`, `rescan`) mit Status und Ergebnis | `id` |
| `volumes` | Partition/Dateisystem je Festplatte, Belegung, Indexstatus | (`disk_id`, `volume_key`) |
| `files` | Dateiindex (Pfad relativ zum Volume, `parent` = Ordner (vom Server berechnet), Name, Endung, Größe, Änderungsdatum) | `volume_id` + `scan_id` |
| `copy_requests` / `copy_items` | „Datei anfordern“: Anfrage (Anfordernder, Zielclient/-platte/-ordner) und je Datei ein Eintrag mit Zustand (`waiting_approval`, `waiting_disk`, `queued`, `running`, `done`, `failed`, `denied`, `cancelled`, `expired`), Phase (`local`/`upload`/`download`), Lease und Ablauf; Logik in `services/copies.py` | `id` (uuid) |
| `disk_attachments` | Anhänge an Platten (Löschprotokolle): Anzeigename, Größe, SHA-256, hochgeladen von, Zeitpunkt, `detected_serial`, `document_date` (aus dem PDF); `disk_id` NULL = noch offen (nur für den Hochladenden sichtbar); die Datei liegt unter der `id` im Ordner `attachments/` neben der DB; bleiben bei Übernahme, fallen mit der Platte weg | `id` (uuid) |
| `client_copy_targets` | Standard-Zielordner (Platte, Volume, Pfad) für angeforderte Dateien je Client | `client_id` |
| `directories` | Ordnerindex je Scan für den Dateibrowser (Pfad, Elternordner, Dateizahl und Größe samt Unterordnern); entsteht bei `finish_index`, `volumes.dirs_scan_id` merkt den Stand | `volume_id` + `scan_id` + `path` |
| `smart_snapshots` | SMART-Verlauf inkl. Roh-JSON | `disk_id`, `taken_at` |
| `labels` | Name (je Besitzer eindeutig), Kategorie, Farbe, `owner_user_id` | (`owner_user_id`, `name`) |
| `disk_labels` | n:m-Zuordnung | (`disk_id`, `label_id`) |

**Identität einer Festplatte (`disk_key`):** `sn:<SERIENNUMMER>` → sonst `wwn:<wwn>` → sonst
`fp:<hash>` aus Modell, Größe und Volume-Schlüsseln. Die Seriennummer ist unter Linux und
Windows gleich, dadurch wird eine Platte an beiden Systemen als dieselbe erkannt.

**Identität eines Volumes (`volume_key`):** `part:<GPT-Partitions-GUID>` (unter Linux und Windows
identisch) → sonst `fs:<Dateisystem-UUID>` (Linux) bzw. `winvol:<Volume-ID>` (Windows).

**Dateiindex-Transaktion:** Ein Scan erhält eine `scan_id`, schreibt in Stapeln à 5000 Dateien
und setzt erst am Ende `volumes.active_scan_id`. Bis dahin sieht die Suche den vorherigen
vollständigen Stand. Bei Abbruch/Fehler wird der neue Stand verworfen.

## 5. Wichtige Entscheidungen (ADR-Kurzform)

| Datum | Entscheidung | Begründung |
|---|---|---|
| 2026-09-23 | **Python 3.11+, FastAPI, SQLAlchemy 2, Jinja2** | läuft unverändert unter Linux und Windows, gut wartbar, API und Oberfläche aus einem Prozess, einfach zu containerisieren. |
| 2026-09-23 | **Server-gerenderte Oberfläche ohne JS-Framework/Build-Schritt** | keine Node-Toolchain nötig, funktioniert offline und ohne CDN; kleine JS-Helfer nur als Progressive Enhancement. |
| 2026-09-23 | **Hot-Plug per Polling statt udev/WMI-Events** | eine Implementierung für beide Plattformen, robust, 5 s Latenz reicht; Events können später ergänzt werden. |
| 2026-09-23 | **SMART über smartmontools (`smartctl --json`)** | de-facto-Standard, auf Linux und Windows verfügbar, maschinenlesbar. |
| 2026-09-23 | **Agent/Sink-Trennung, HTTP-Ingest schon in 0.1** | Umzug auf den Unraid-Server erfordert nur Konfiguration (`server_url`), keinen Umbau. |
| 2026-09-23 | **Alembic-Migrationen ab der ersten Version** | Schemaänderungen bleiben für bestehende Datenbanken (SQLite wie PostgreSQL) sicher. |
| 2026-09-23 | **Volumes werden nie automatisch gelöscht**, nur als „nicht mehr vorhanden“ markiert | Windows sieht z. B. ext4-Partitionen nicht; ein Wechsel des Betriebssystems darf keinen Index löschen. Löschen erfolgt bewusst in der Oberfläche. |
| 2026-09-23 | **Unbekannte Werte überschreiben keine bekannten** (Label, Dateisystem, SMART, Belegung) | Offline-Übersicht soll den letzten bekannten Stand zeigen. |
| 2026-09-23 | **Systemvolumes (`/`, `/boot`, `C:\`) werden standardmäßig nicht indiziert** | Fokus auf Datenplatten; per `index_system_volumes = true` änderbar. |
| 2026-09-23 | **Dezimale Größeneinheiten (TB = 10¹²)** | entspricht der Herstellerangabe auf dem Etikett. |
| 2026-09-23 | **Doubletten ohne Prüfsummen, zur Laufzeit berechnet** | Kein Lesen der Platten nötig, funktioniert auch offline, keine Schemaänderung. Ordner-Signatur = Anzahl, Größe, Summe der Hashes (rel. Pfad, Größe). Nachteil: „Name+Größe“ ist ein starker Hinweis, aber kein Beweis; Inhaltshash wäre eine spätere Erweiterung (Roadmap). |
| 2026-09-23 | **Änderungserkennung über die Belegung (statvfs), nicht per inotify** | Billig, plattformübergreifend, kein Watcher je Verzeichnis. Blind für reines Verschieben innerhalb einer Platte (Belegung gleich) – das erfasst weiterhin der 24-h-Neuindex. Ohne Mindeständerung, Mindestabstand und Ausnahme für Systemvolumes indizierte ein Agent seine Systemplatte im Dauerlauf neu (Protokolle und Caches ändern die Belegung ständig; 78 Neuindizes in 2,5 h). |
| 2026-09-23 | **Umbenennen nur lokal und nur bei Loopback-Server** | Schreibt auf den Datenträger; solange es kein Login gibt, darf das nicht über das Netz auslösbar sein. Berechtigung über polkit statt sudoers. |
| 2026-09-23 | **Neu formatiert = gleiche Partition mit neuer Dateisystem-UUID → Index verwerfen; neue Partitions-GUID = neues Volume** | Volumes werden über die GPT-GUID identifiziert (MBR: Dateisystem-UUID); ein Neupartitionieren erzeugt also neue Volumes, das alte bleibt als „nicht mehr vorhanden“ stehen und kann manuell gelöscht werden. |
| 2026-09-23 | **Auto-Einhängen standardmäßig an, über udisks2 (schreibbar wie im Dateimanager)** | Ohne Einhängen sind Belegung und Dateiindex nicht erfassbar. Schreibgeschützt einhängen wurde verworfen, weil Daten zwischen Platten verschoben werden sollen. Abschaltbar mit `auto_mount = false`. |
| 2026-09-23 | **Hersteller/Serie aus smartmontools-`drivedb.h` statt eigener Datenpflege** | Die Liste wird von der Community gepflegt und liegt mit smartmontools bereits auf dem Rechner; `sudo update-smart-drivedb` aktualisiert sie. Ergänzt um eine kleine Präfix-Tabelle für den Hersteller. Grenzen: Familien sind teils technisch (Enterprise-Reihen) oder fehlen (neue Modelle) – dann bleibt die Serie leer. |
| 2026-09-26 | **Agent-Programm: pystray + pywebview in einem PyInstaller-Paket, Einstellungsfenster als eigener Prozess, Austausch über Statusdatei** | Beide Bibliotheken laufen unter Windows und Linux; pywebview ist schon im Projekt (GUI). Tray- und Fensterbibliothek wollen jeweils die Hauptschleife (unter Linux beide GTK, unter Windows Win32 vs. WinForms), deshalb getrennte Prozesse. Das Fenster schreibt nur `config.toml`; das Tray erkennt die Änderung und startet den Agenten neu. Der Verbindungsstatus wird aus den ohnehin stattfindenden Sink-Aufrufen abgeleitet, ohne zusätzlichen Netzverkehr. Ein Programm ohne Python-Installation ist für Windows-Nutzer die einzige zumutbare Verteilung. |
| 2026-09-26 | **Agent bleibt in Python; ein Programm für beide Betriebsarten; Linux nutzt System-GTK; smartctl.exe wird mitgeliefert** | Ein Neubau nur des Agenten in Go hätte kleinere Dateien gebracht, der lokale Betrieb bräuchte dann aber zusätzlich den Python-Server (doppelte Pflege, Größenvorteil weg). Oberfläche und DB-Bibliotheken kosten im Paket nur wenige MB. Unter Linux war das mitgelieferte GTK der Großteil der Datei (Symbole, ICU) und passte nicht sicher zum ohnehin vom System geladenen WebKit. smartctl.exe unverändert aus dem offiziellen Installer; GPL-Pflichten: Lizenz im Paket, Quellcode derselben Version neben der Datei im Release. Adminrechte für SMART richtet der Nutzer selbst per Aufgabenplanung ein (Anleitung). |
| 2026-09-26 | **MIT-Lizenz; Windows-Signatur über SignPath Foundation** | Kostenlose Signatur für Open-Source-Projekte, Signieren direkt aus GitHub Actions mit manueller Freigabe je Release. Voraussetzung ist eine OSI-Lizenz; MIT ist die einfachste und verträgt sich mit dem mitgelieferten (eigenständigen, GPL-lizenzierten) smartctl. Signiert wird nur die eigene .exe, smartctl bleibt Upstream-Binärdatei. |
| 2026-09-26 | **README und Code-Signing-Richtlinie auf Englisch (README.de.md als deutsche Fassung), Rest bleibt deutsch** | Die SignPath-Prüfung und Nutzer außerhalb des deutschen Sprachraums sehen zuerst README und Richtlinie. GitHub kennt keine Sprachumschaltung; üblich ist `README.md` englisch plus `README.<sprache>.md` mit Links oben. Oberfläche und ausführliche Anleitungen bleiben vorerst deutsch (Übersetzung wäre ein eigenes Vorhaben). |
| 2026-09-26 | **Server führt nichts auf Platten aus; Agenten holen Aufträge ab (Polling)** | Der Server läuft auf einem anderen Rechner (Unraid) und darf keine Kommandos an Rechner „durchreichen“. Der Agent verbindet sich ausgehend (NAT/Firewall-freundlich), prüft jeden Auftrag gegen seinen eigenen Stand und ignoriert Gerätepfade aus dem Auftrag. Aufträge sind auf eine feste Liste (`rename_label`, `rescan`) beschränkt. |
| 2026-09-26 | ~~Ein Passwort + signiertes Cookie statt Benutzerverwaltung~~ (ersetzt, s. u.); **Server im Netz nur mit Passwort** | Ein fehlendes Passwort darf den Server nicht unbemerkt öffnen. Bleibt bestehen: Betrieb im Netz nur mit Anmeldung; `DISKATLAS_PASSWORD` ist dafür nur beim allerersten Start (solange es keinen Benutzer gibt) Pflicht. |
| 2026-09-26 | **Benutzer mit Antrag und Admin-Freischaltung; Clients mit eigenem Token** | Der Server soll über einen Reverse-Proxy im Internet erreichbar sein und mehrere Personen bedienen. `DISKATLAS_PASSWORD` legt nur noch den Admin an (nur beim allerersten Start, danach zählt das Passwort in der Datenbank). Jeder darf einen Antrag stellen, aber erst der Admin schaltet frei; abgelehnte Anträge werden gelöscht. |
| 2026-09-26 | **Ingest nur mit Client-Token, nie mit Browser-Sitzung; kein gemeinsames Server-Token mehr** | Ein gemeinsames Token macht jeden Agenten zum Vollzugriff und lässt sich nicht einzeln widerrufen. Jetzt hat jeder Client ein eigenes Token (Widerruf = Client löschen) und handelt als sein Besitzer – Grundlage für Besitz und Berechtigungen je Platte. Ohne Anmeldung (lokaler Betrieb) gibt es keine Clients, der Ingest ist dort offen wie die übrige Oberfläche. Alte `[server] api_token`-Einträge in Konfigurationsdateien werden mit Warnung ignoriert. |
| 2026-09-27 | **Relay: Ende-zu-Ende verschlüsselt, seriell, begrenzter Platz** | Vorgabe des Betreibers: Der Server soll nichts lesen können (auch keine Dateinamen) und nicht volllaufen. Verschlüsselung in den Agenten (X25519 + HKDF + AES-256-GCM je Stück, Stücknummer/Ende beglaubigt); je Datei höchstens ein Stück im Relay, weiter erst nach Quittung des Empfängers; global eine Datei gleichzeitig (`relay.SLOTS`) und `DISKATLAS_RELAY_MAX_BYTES` als Obergrenze. Grenze: ein aktiv manipulierender Server könnte einen falschen öffentlichen Schlüssel unterschieben (kein Schutz durch Schlüsselvergleich außerhalb des Servers). |
| 2026-09-26 | **Fremde Clients ändern nie etwas an einer vergebenen Platte** (auch nicht SMART/„angeschlossen“; Abweichung vom ersten Entwurf, der das noch erlauben wollte) | `disk_key` und Rechnername sind frei fälschbar; sonst könnte ein Benutzer fremde Platten als „defekt“ oder „abgesteckt“ markieren oder deren Dateiindex überschreiben. Der Besitzer sieht stattdessen einen Übernahmeantrag. Aufträge, Rechnernamen und Verbindungsstatus sind deshalb ebenfalls an den Benutzer gebunden. |
| 2026-09-26 | **Besitzwechsel nur mit Zustimmung, dabei entfallen die Angaben des Vorbesitzers** | Notizen, Lagerorte, Labels und Freigaben sind privat und sollen nicht mit der Platte wandern. |
| 2026-09-26 | **Freigabe je Platte statt pauschal; Admin sieht alles; Herrenloses nur der Admin** | Vorgabe des Betreibers. Alt-Platten werden über *Verwaltung → Herrenlose Platten* dem gewünschten Benutzer übergeben. |
| 2026-09-26 | **Labels und Schachtzuordnung je Benutzer** | Sonst würden Label-Namen zwischen Benutzern sichtbar und änderbar; ein globales `UNIQUE(name)` wich `UNIQUE(owner_user_id, name)`. |
| 2026-09-26 | **SQLite-Migrationen laufen ohne Fremdschlüsselschutz** | Tabellen-Neuaufbau (DROP/RENAME) löscht sonst per CASCADE abhängige Daten; Regressionstest in `test_config_db.py`. **Jede künftige Migration mit Test an einer Datenbank-Kopie prüfen.** |
| 2026-09-27 | **Schächte sind Eigenschaft des Clients, Standard: keine** | Schächte sind Hardware eines bestimmten Rechners; ein Benutzer hat mehrere Rechner und nur manche mit Wechselrahmen. Der Portzustand (`host_states`) liegt unter dem Schlüssel `client:<id>` statt unter dem frei wählbaren Rechnernamen (kein Schema-Umbau nötig, keine Namenskollisionen). Alte Zuordnungen übernimmt der passende Client beim ersten Heartbeat mit Ports (Löschen des alten Settings entscheidet atomar). Im lokalen Betrieb ohne Clients bleibt eine einzige Zuordnung in `settings`. |
| 2026-09-27 | **„Client, der die Platte zuletzt sah“ als einziger Client-Filter** | Gilt für Platten und ihre Dateien; ein zweites Konzept „Client, der indiziert hat“ bringt kaum Nutzen. Bestehende Platten haben den Client erst nach dem nächsten Scan. |
| 2026-10-25 | **„Leer“ nur bei Gewissheit; die Automatik nimmt nur ihr eigenes Label ab** | Ein falsches „leer“ kann zum Überschreiben einer vollen Platte führen. Deshalb zählen nicht eingehängte/verschlüsselte Dateisysteme und ein Index mit 0 Dateien bei deutlich belegtem Speicher (> 1 GiB + 0,1 %) als „unbekannt“. `disks.empty_label_id` merkt, welches Label die Automatik gesetzt hat; von Hand gesetzte oder abgenommene Labels respektiert sie. Einstellung je Benutzer auf der Labels-Seite (funktioniert auch ohne Anmeldung, dann in `settings`). |
| 2026-10-25 | **Verschwundene Partitionen verwerfen ihren Index** | Nach nwipe oder Neupartitionierung fand die Suche sonst Dateien, die es nicht mehr gibt. Bisher wurde nur bei neuer Dateisystem-UUID verworfen; jetzt auch, wenn die Partition bei angeschlossener Platte fehlt. |
| 2026-10-25 | **Anhänge als Dateien neben der Datenbank, nicht in ihr** | PDFs bis 20 MB würden die SQLite-Datei aufblähen und jede Sicherung verlangsamen. Zufallsnamen (nie der Name des Benutzers), Prüfung auf `%PDF-`, Auslieferung nur als Download mit `nosniff` und `CSP: sandbox`. Der Ordner richtet sich nach der benutzten Datenbank, damit nie ein fremder Datenordner aufgeräumt wird; er muss mitgesichert werden. |
| 2026-10-25 | **Zuordnung nur über die eigenen Seriennummern, keine Annahmen über das nwipe-Format** | Ohne Beispiel-PDF wären feste Feldnamen geraten. Gesucht wird nur, ob eine Seriennummer einer Platte, die der Benutzer ändern darf, im Text steht (ohne Sonder-/Leerzeichen, mindestens 6 Zeichen, die längere gewinnt); sonst bleibt das Protokoll offen. pypdf liest nur die ersten 5 Seiten, Fehler ergeben „nichts erkannt“. |
| 2026-10-25 | **Schlüssel der Zielrechner im Agenten merken („trust on first use“)** | Ein Fingerabdruck nur in der Weboberfläche schützt nicht vor einem manipulierten Server, denn der zeigt ja auch die Weboberfläche. Deshalb merkt sich der sendende Agent den Schlüssel je Ziel-Client (`relay-peers.json` im Datenordner) und sendet bei Änderung nicht. Neuinstallation am Ziel → im Einstellungsfenster „vergessen“. |
| 2026-10-25 | **Relay setzt fort; Neubeginn nur mit neuem Schlüssel** | Abbrüche verwerfen den Relay-Stand nur in Endzuständen. Der Sender speichert seinen Einmal-Schlüssel samt Größe/Änderungszeit der Quelle (`relay-resume/`, 0600) und setzt nur bei unveränderter Quelle fort; sonst meldet er `restart`, Server und Empfänger beginnen von vorn. So wird eine AES-GCM-Nonce nie mit anderem Klartext wiederverwendet. Ob „weg“ endgültig ist, fragt der Agent beim Server nach (`/ingest/transfers/{id}/state`). |
| 2026-10-25 | **Laufende Indizierung mit Fortschrittszeit statt nur Status** | Der Server kann nicht wissen, ob ein Agent noch arbeitet. `volumes.index_touched_at` (bei Beginn und jedem Stück) und `pending_scan_id` machen „läuft“ prüfbar: ohne Fortschritt seit 30 min gilt der Lauf als abgebrochen (beim Heartbeat). Der Agent wiederholt gescheiterte Scans mit wachsendem Abstand (10 min bis 4 h) statt erst nach 24 h. |
| 2026-10-25 | **Keine großen Löschungen in Anfragen; Aufräumen im Hintergrund** | SQLite hat einen Schreiber zur Zeit; auf Unraid (`/mnt/user`, FUSE) dauerte das Löschen von 846 000 Zeilen länger als das Sperr-Zeitlimit (30 s), andere Anfragen bekamen „database is locked“. `finish_index`/`begin_index`/`_reset_index` schalten nur noch um und setzen `volumes.purge_pending`; `services/maintenance.py` löscht im Hintergrund in Häppchen (5 000 Zeilen, 0,25 s Pause) und baut fehlende Ordnerindizes (erst lesen, dann kurz schreiben). Zeilen des laufenden Scans (`pending_scan_id`, auch beim Import) bleiben unberührt. |
| 2026-11-14 | **Statische Dateien mit relativen Pfaden (`/static/…`) statt `url_for`** | Hinter dem Tailscale-HTTPS-Proxy erzeugte `url_for` absolute `http://`-Adressen; der Browser blockierte CSS/JS als gemischten Inhalt. Relative Pfade funktionieren hinter jedem Proxy ohne Zusatzkonfiguration. |
| 2026-11-14 | **Barcode-Erkennung im Browser mit zxing-cpp (WebAssembly), lokal ausgeliefert** | Safari hat kein `BarcodeDetector`; ZXing-JS las kleine Etiketten-Barcodes nicht. Ponyfill `barcode-detector` + `zxing_reader.wasm` liegen in `static/vendor/` (kein CDN, offline per Service Worker); Kamera in 4K, abwechselnd Hilfsrahmen in voller Auflösung und ganzes Bild. Barcodes bleiben der Hauptweg; QR-Etiketten und OCR nur als Ergänzung (Roadmap). |
| 2026-11-14 | **Scanner: Details nur auf Tipp, Live-Rahmen ohne Nachziehen, Beschriftung je Gerät einstellbar** | Wunsch des Betreibers: ein automatisch aufgehendes Fenster verdeckt das Bild, nachlaufende Rahmen stören. Rahmen leben so lange wie die Erkennung (TTL aus der Zykluszeit), Schilder werden ohne Überlappung platziert; die Auswahl der Angaben liegt im `localStorage` des Geräts (kein Server-Zustand). |
| 2026-11-30 | **Keine Datenbankzugriffe in der Ereignisschleife; unwichtige Schreibvorgänge warten kurz** | Middleware und `async`-Routen laufen in der einen Ereignisschleife von Uvicorn. Eine Abfrage, die dort auf die SQLite-Sperre wartet (bis 30 s), hält alle Anfragen an. Die Anmeldeprüfung (`auth.identify`) läuft daher per `run_in_threadpool`; Nebensachen wie `clients.last_seen` warten höchstens 1 s (`PRAGMA busy_timeout`) und fallen sonst aus. |
| 2026-09-26 | **PBKDF2 aus der Standardbibliothek statt bcrypt/argon2** | Das Projekt hält die Abhängigkeiten bewusst klein (PyInstaller-Größe). 600 000 Runden SHA-256 mit Salt je Passwort (Wert steht im Hash, kann später erhöht werden). Client-Tokens sind zufällig und lang, dort genügt SHA-256. |
| 2026-09-26 | **Sitzung pro Benutzer, Passwort-Hash in der Cookie-Signatur** | Passwortwechsel meldet alle Sitzungen dieses Benutzers ab, ohne Sitzungstabelle. Namen werden ohne Beachtung der Groß-/Kleinschreibung verglichen („Anna“ vs. „anna“ wären verwechselbar). |
| 2026-09-26 | **Barcode-Erkennung im Browser mit lokal ausgelieferter ZXing-Bibliothek; Kamera nur über HTTPS (Tailscale)** | iOS-Safari hat kein `BarcodeDetector`; ZXing deckt Code128/39/DataMatrix/QR ab und läuft offline. `getUserMedia` verlangt einen sicheren Kontext, daher HTTPS über `tailscale serve`. Nur der erkannte Text geht an den Server. |
| 2026-09-23 | **Schächte über den SATA-Port (`/sys/block/sdX → ataN`), live aus sysfs, Zuordnung in `bays.json`** | Port ist an den Anschluss gebunden und ändert sich beim Plattenwechsel nicht (Gerätename/Mountpunkt schon). Keine Schemaänderung nötig; gilt nur für den Rechner, an dem die Schächte sitzen. |
| 2026-09-23 | **„Systemdatenträger ignorieren“ ist eine reine UI-Einstellung (Cookie), Kriterium = Label „System“** | Die API bleibt vollständig; das Label ist bereits das vorhandene Ordnungsmittel des Nutzers. |

## 6. Plattformhinweise

**Linux Mint / Ubuntu**
- Benötigt: `python3-venv`, `smartmontools`, `util-linux` (lsblk ≥ 2.37 für `MOUNTPOINTS`).
- SMART braucht root: entweder `scripts/setup-smartctl-sudo.sh` (sudoers-Regel nur für
  smartctl) oder den Agenten als root starten.
- Dateien werden nur auf **eingehängten** Volumes indiziert (Automount von Cinnamon genügt).
- Agent-Programm `diskatlas-agent`: gebaut für Ubuntu 24.04 / Linux Mint 22 (ca. 18 MB). Nutzt
  GTK 3, WebKitGTK 4.1 und AyatanaAppIndicator **des Systems** (nicht mitgeliefert). Tray-Symbol
  über AppIndicator (Cinnamon, KDE, XFCE; GNOME nur mit Erweiterung).

**Windows 10/11**
- Benötigt: Python 3.11+, smartmontools für Windows (`smartctl.exe`, wird auch unter
  `C:\Program Files\smartmontools\bin` gefunden).
- SMART braucht eine Administrator-Konsole bzw. die geplante Aufgabe aus
  `deploy/windows/install-autostart.ps1`.
- Noch nicht auf echter Hardware getestet (nur Parser-Tests mit Beispieldaten).
- Agent-Programm `DiskAtlas-Agent.exe` (ca. 30 MB): braucht die WebView2-Laufzeit (bei
  Windows 10/11 meist vorhanden) und bringt `smartctl.exe` (smartmontools, GPL v2) mit; ein
  installiertes smartmontools hat Vorrang. Ohne Administratorrechte ist **SMART nicht lesbar**;
  Einrichtung einer geplanten Aufgabe mit höchsten Rechten: [docs/AGENT.md](docs/AGENT.md).
  Noch nicht signiert (SmartScreen-Warnung beim ersten Start); Signatur über SignPath Foundation
  vorbereitet ([docs/CODE_SIGNING.md](docs/CODE_SIGNING.md)).

**Docker / Unraid**
- Container betreibt nur den Server. Scans erfolgen durch Agenten auf den Rechnern
  (`[agent] server_url = "http://unraid:8765"`, `api_token` = Token des Clients aus der Konto-Seite).
- Der Container braucht `DISKATLAS_PASSWORD` **nur beim allerersten Start**: Startpasswort des Benutzers „Admin“
  (wird beim allerersten Start in die Datenbank übernommen). Weitere Benutzer beantragen den
  Zugang unter `/register`. Ein gemeinsames Server-Token gibt es nicht mehr.
- Daten unter `/data` (SQLite) oder PostgreSQL per `DISKATLAS_DATABASE_URL`.
- Image: `ghcr.io/realcommerzpunk/diskatlas` (GitHub Actions bei `v*`-Tags), Unraid-Vorlage
  `deploy/unraid/diskatlas.xml`. Einrichtung, Tailscale-HTTPS (Voraussetzung für die iPhone-
  Kamera) und Agent: [docs/UNRAID.md](docs/UNRAID.md).

## 7. Konfiguration

Siehe [`config.example.toml`](config.example.toml). Reihenfolge: Standardwerte < Datei
(`~/.config/diskatlas/config.toml` bzw. `%APPDATA%\diskatlas\config.toml`) < Umgebungsvariablen
(`DISKATLAS_DATABASE_URL`, `DISKATLAS_SERVER_URL`, `DISKATLAS_API_TOKEN` (nur Agent), `DISKATLAS_HOST`,
`DISKATLAS_PORT`, `DISKATLAS_HOST_NAME`, `DISKATLAS_SMARTCTL`). Unbekannte Optionen führen zu
einem Fehler, damit Tippfehler auffallen.

## 8. Roadmap

Was erledigt ist, was offen ist und in welcher Reihenfolge: **[docs/ROADMAP.md](docs/ROADMAP.md)**.
(Bis Oktober 2026 stand hier eine Liste; ihre offenen Punkte sind dort einsortiert.)

## 9. Entwicklung

```bash
python3 -m venv .venv && . .venv/bin/activate      # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest                   # Tests
ruff check src tests     # Linting
diskatlas run -v         # Dashboard + Agent mit ausführlichem Log
```

**Schemaänderung:** Modell in `db/models.py` ändern, dann Migration erzeugen:

```bash
python - <<'EOF'
from alembic import command
from diskatlas.db import alembic_config
cfg = alembic_config(); cfg.set_main_option("sqlalchemy.url", "sqlite:///tmp-migration.db")
command.upgrade(cfg, "head"); command.revision(cfg, message="kurze beschreibung", autogenerate=True)
EOF
rm tmp-migration.db
```

Der Test `test_migrations_match_models` schlägt fehl, wenn eine Migration fehlt.

**Migrationen an echten Daten prüfen:** Kopie der Datenbank ziehen (bei WAL-Modus mit
`diskatlas db copy --to sqlite:///kopie.db`), `DISKATLAS_DATABASE_URL=sqlite:///kopie.db diskatlas
db upgrade` ausführen und die Zeilenzahlen aller Tabellen vorher/nachher vergleichen. Unter SQLite
bauen z. B. `create_foreign_key` und `drop_constraint` die Tabelle neu auf; `Database.upgrade()`
schaltet dafür den Fremdschlüsselschutz ab, damit kein `ON DELETE CASCADE` Daten löscht
(Regressionstest `test_upgrade_keeps_dependent_rows_when_sqlite_rebuilds_a_table`).
Migrationen mit Löschung/Umbau immer zuerst an einer Kopie ausprobieren.

**Git-Workflow:** `main` ist stets lauffähig; Arbeit in Feature-Branches (`feature/…`,
`fix/…`), Pull Request, CI muss grün sein. Commit-Nachrichten im Imperativ, kurz und deutsch
oder englisch – aber einheitlich pro Projekt.

**Release:** `[Unreleased]` im CHANGELOG pflegen →
`python scripts/bump_version.py minor` → Commit → Tag `vX.Y.Z` → Push mit Tags.

**Sitzungsende (Claude Code):** `/SessionEnde` (`.claude/commands/SessionEnde.md`) bringt Memory,
CHANGELOG, ROADMAP, PROJECT.md und `docs/CLAUDE.md` auf den Stand und reicht sie per PR ein.

**CI:** `pytest-timeout` (5 min je Test) und 30 min je Lauf; große Testdaten nie als
`pytest.mark.parametrize`-Werte übergeben (pytest schreibt sie in jeden Fehlerbericht).

## 10. Pflegeregeln

1. **Jede Änderung** am Verhalten wird im [CHANGELOG](docs/CHANGELOG.md) unter `[Unreleased]`
   eingetragen – im selben Commit.
2. **Diese Datei** wird aktualisiert, wenn sich Funktionsumfang (§2), Architektur (§3),
   Datenmodell (§4), Entscheidungen (§5), Plattformhinweise (§6) oder Konfiguration (§7)
   ändern. Erledigte und neue Roadmap-Punkte werden in [docs/ROADMAP.md](docs/ROADMAP.md)
   gepflegt. Neue Entscheidungen werden in §5 mit Datum **angehängt**, alte nicht
   gelöscht, sondern ggf. als „ersetzt durch …“ markiert.
3. Kopfzeile (Version, Status, Datum) bei jedem Release aktualisieren.
4. Versionsnummer ausschließlich über `scripts/bump_version.py` ändern (Semantic Versioning:
   MAJOR = inkompatible Änderung an API/Datenbank ohne Migration, MINOR = neue Funktion,
   PATCH = Fehlerbehebung).

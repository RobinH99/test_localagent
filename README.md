# qwen-flux-agent

Ein lokaler KI-Agent für den Mac. **Qwen3** (über Ollama) versteht deine Wünsche und schreibt den Bild-Prompt, **FLUX.1 schnell** (über [mflux](https://github.com/mflux-community/mflux)) erzeugt das Bild. Alles läuft offline auf deinem Mac.

```
Du ──► agent.py ──► Qwen3 (Ollama) ──► Tool-Call create_image(prompt) ──► mflux / FLUX.1 ──► outputs/bild_….png
```

## Voraussetzungen

- Mac mit Apple-Chip (M1–M4), am besten mit 16 GB RAM oder mehr
- [Ollama](https://ollama.com/download) installiert und `ollama pull qwen3:8b` ausgeführt
- **Python 3.11 oder neuer.** Prüfen mit `python3 --version`. Das vorinstallierte Python von macOS (3.9) ist zu alt, ein neueres installierst du mit `brew install python@3.12`.
- **Ca. 35 GB freier Speicherplatz.** FLUX.1 schnell wird beim ersten Bild von Hugging Face heruntergeladen.

## Installation

```bash
git clone <deine-repo-url> qwen-flux-agent
cd qwen-flux-agent
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Starten

```bash
source .venv/bin/activate   # in jedem neuen Terminal
python agent.py
```

Beispiele:

- `Mach mir ein Bild von einem Bernhardiner auf einem Berggipfel bei Sonnenaufgang`
- `Jetzt das Gleiche als Aquarell im Hochformat`
- `Welche Bilder habe ich schon erstellt?`

Befehle im Chat: `neu` setzt das Gespräch zurück, `exit` beendet den Agenten.

Das **erste Bild** dauert lange, weil das Modell heruntergeladen wird. Danach dauert ein Bild je nach Mac etwa 20 Sekunden bis 2 Minuten.

## Einstellungen (Umgebungsvariablen)

| Variable | Standard | Bedeutung |
|---|---|---|
| `AGENT_MODEL` | `qwen3:8b` | Ollama-Modell für den Agenten (braucht Tool-Support) |
| `FLUX_MODEL` | `schnell` | `schnell` (frei, schnell) oder `dev` (bessere Qualität, Hugging-Face-Login nötig) |
| `FLUX_QUANTIZE` | `4` | `4` = wenig RAM, `8` = bessere Qualität (ab ca. 24 GB RAM) |
| `OPEN_IMAGES` | `1` | `0`, wenn Bilder nicht automatisch in Vorschau öffnen sollen |

Beispiel: `FLUX_QUANTIZE=8 python agent.py`

## Projektstruktur

```
agent.py          Agent-Schleife: Chat mit Qwen3, führt Tool-Calls aus
tools.py          Werkzeuge (create_image, list_images)
requirements.txt  Python-Pakete
outputs/          erzeugte Bilder (nicht im Git)
```

## Eigenes Werkzeug hinzufügen

1. In `tools.py` eine Funktion mit Typ-Hinweisen und Docstring (inkl. `Args:`) schreiben.
2. Sie in die Liste bei `TOOLS = …` unten in `tools.py` eintragen.

Fertig. Ollama erzeugt die Tool-Beschreibung für das Modell automatisch aus dem Docstring.

## Probleme?

| Meldung | Lösung |
|---|---|
| `mflux ist nicht installiert` | `.venv` aktivieren und `pip install -r requirements.txt` ausführen |
| `Connection refused` | Ollama-App starten |
| `model "qwen3:8b" not found` | `ollama pull qwen3:8b` ausführen |
| Mac wird sehr langsam oder Absturz beim Bild | `FLUX_QUANTIZE=4` verwenden, kleinere Bilder (z.B. 768x768) verlangen, andere Apps schliessen |

"""Werkzeuge, die der Agent benutzen darf.

Jede Funktion braucht Typ-Hinweise und einen Docstring mit "Args:".
Daraus baut die ollama-Bibliothek automatisch die Tool-Beschreibung für das Modell.
"""

import os
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

OUTPUT_DIR = Path(__file__).parent / "outputs"
FLUX_MODEL = os.getenv("FLUX_MODEL", "schnell")        # "schnell" (schnell, frei) oder "dev"
FLUX_QUANTIZE = os.getenv("FLUX_QUANTIZE", "4")         # 4 = wenig RAM, 8 = bessere Qualität
OPEN_IMAGES = os.getenv("OPEN_IMAGES", "1") == "1"      # Bild nach dem Erstellen in Vorschau öffnen


def _find_mflux() -> str | None:
    """Sucht das Programm mflux-generate (in der .venv oder im PATH)."""
    venv_bin = Path(sys.executable).parent / "mflux-generate"
    if venv_bin.exists():
        return str(venv_bin)
    return shutil.which("mflux-generate")


def _snap16(value: int) -> int:
    """FLUX braucht Breite/Höhe als Vielfaches von 16 (zwischen 256 und 1536)."""
    value = max(256, min(1536, int(value)))
    return value - value % 16


def create_image(prompt: str, width: int = 1024, height: int = 1024, steps: int = 2, seed: int = -1) -> str:
    """Erstellt ein Bild mit dem lokalen Bildmodell FLUX.1 und speichert es als PNG.

    Args:
        prompt: Detaillierte Bildbeschreibung auf Englisch (Motiv, Stil, Licht, Perspektive)
        width: Bildbreite in Pixeln, z.B. 1024 (Querformat 1344, Hochformat 768)
        height: Bildhöhe in Pixeln, z.B. 1024 (Querformat 768, Hochformat 1344)
        steps: Anzahl Rechenschritte, 2 bis 4 für schnell (mehr = besser, aber langsamer)
        seed: Zufallswert für reproduzierbare Bilder, -1 für zufällig

    Returns:
        Pfad zur gespeicherten Bilddatei oder eine Fehlermeldung
    """
    mflux = _find_mflux()
    if not mflux:
        return "Fehler: mflux ist nicht installiert. Bitte 'pip install mflux' in der .venv ausführen."

    OUTPUT_DIR.mkdir(exist_ok=True)
    out_file = OUTPUT_DIR / f"bild_{datetime.now():%Y%m%d_%H%M%S}.png"

    cmd = [
        mflux, "--model", FLUX_MODEL,
        "--prompt", prompt,
        "--steps", str(max(1, int(steps))),
        "--width", str(_snap16(width)),
        "--height", str(_snap16(height)),
        "--quantize", FLUX_QUANTIZE,
        "--output", str(out_file),
    ]
    if int(seed) >= 0:
        cmd += ["--seed", str(int(seed))]

    print(f"   🎨 FLUX rechnet … (beim ersten Mal wird das Modell heruntergeladen)")
    result = subprocess.run(cmd)  # Fortschrittsbalken von mflux bleibt sichtbar
    if result.returncode != 0 or not out_file.exists():
        return f"Fehler: Bildgenerierung fehlgeschlagen (Exit-Code {result.returncode})."

    if OPEN_IMAGES and sys.platform == "darwin":
        subprocess.run(["open", str(out_file)])
    return f"Bild gespeichert: {out_file}"


def list_images() -> str:
    """Listet alle bisher erstellten Bilder im Ordner outputs auf.

    Returns:
        Liste der Bilddateien
    """
    if not OUTPUT_DIR.exists():
        return "Noch keine Bilder vorhanden."
    files = sorted(p.name for p in OUTPUT_DIR.glob("*.png"))
    return "\n".join(files) or "Noch keine Bilder vorhanden."


# Alle Werkzeuge, die der Agent kennt. Neue Funktion schreiben und hier eintragen.
TOOLS = {f.__name__: f for f in [create_image, list_images]}

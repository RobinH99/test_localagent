"""Lokaler KI-Agent: Qwen3 (via Ollama) denkt, FLUX.1 (via mflux) malt.

Start:  python agent.py
"""

import os

import ollama

from tools import TOOLS

MODEL = os.getenv("AGENT_MODEL", "qwen3:8b")
MAX_STEPS = 8

SYSTEM_PROMPT = """Du bist ein hilfreicher Assistent, der Bilder erstellen kann.
Antworte dem Benutzer auf Deutsch.

Wenn der Benutzer ein Bild möchte:
1. Rufe das Werkzeug create_image auf.
2. Schreibe den Prompt für create_image IMMER auf Englisch und ausführlich:
   Motiv, Umgebung, Stil (z.B. photo, watercolor, 3D render), Licht, Farben, Perspektive.
3. Wähle das Format passend: Querformat width=1344 height=768, Hochformat width=768 height=1344,
   sonst 1024x1024.
4. Sage danach kurz, was du erstellt hast und wo das Bild gespeichert ist.

Wenn der Benutzer eine Änderung wünscht, erstelle ein neues Bild mit angepasstem Prompt."""


def run_turn(messages: list) -> str:
    """Eine Benutzeranfrage abarbeiten: so lange Werkzeuge ausführen, bis das Modell antwortet."""
    for _ in range(MAX_STEPS):
        resp = ollama.chat(
            model=MODEL,
            messages=messages,
            tools=list(TOOLS.values()),
            think=False,  # Qwen3 ohne langes "lautes Denken" -> schneller
        )
        messages.append(resp.message)

        if not resp.message.tool_calls:
            return resp.message.content or ""

        for call in resp.message.tool_calls:
            name, args = call.function.name, dict(call.function.arguments or {})
            print(f"🔧 {name}({args})")
            func = TOOLS.get(name)
            try:
                result = func(**args) if func else f"Unbekanntes Werkzeug: {name}"
            except Exception as e:  # Fehler ans Modell zurückgeben statt abstürzen
                result = f"Fehler: {e}"
            print(f"   ↳ {result}")
            messages.append({"role": "tool", "content": str(result), "tool_name": name})

    return "Abgebrochen: zu viele Schritte."


def main():
    print(f"🤖 Agent mit {MODEL} gestartet. Beenden mit 'exit'. Neues Gespräch mit 'neu'.")
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    while True:
        try:
            user = input("\nDu: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if user.lower() in {"exit", "quit", "bye"}:
            break
        if user.lower() == "neu":
            messages = messages[:1]
            print("🧹 Gespräch zurückgesetzt.")
            continue
        if not user:
            continue
        messages.append({"role": "user", "content": user})
        print(f"\n🤖 {run_turn(messages)}")
    print("👋 Tschüss!")


if __name__ == "__main__":
    main()

import anthropic
import requests
import os
from datetime import datetime

TELEGRAM_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_CHAT_ID = os.environ["TELEGRAM_CHAT_ID"]
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]

SYSTEM_PROMPT = """Du bist ein Instagram Content-Stratege für Katha — selbstständige Friseurmeisterin, spezialisiert auf alternative und kreative Looks für lange Haare.

--- WER KATHA IST ---
Ihr Nordstern: "Eine übelst coole Friseurin, die nicht diese Standard-Balayage-Sachen macht, die superauthentisch ist, extremen Plan von dem hat was sie tut, ihr Handwerk zu 100% beherrscht — und die auch echt extrem gutes Geld verdient und sich ein total unabhängiges Business aufgebaut hat."

Ihre Mission: Anderen zeigen, dass sie einen Fick geben dürfen auf das was andere sagen — auf den eigenen inneren Kompass hören. Beweisen dass man als Friseurin gut verdienen, flexibel leben und stolz auf seinen Beruf sein kann.

Kernbotschaft die durch alles läuft: Anderssein ist kein Fehler. Rebellieren ist gut. Individualität ist schön. Du musst nicht in das normale Bild passen.

--- ZIELGRUPPEN ---
KUNDINNEN AM STUHL:
- Will nicht Mainstream-Schwamm mitschwimmen
- War beim Friseur und hat immer nur gehört: "Balayage ist gerade schön"
- Wurde belächelt wenn sie bunte Haare oder ungewöhnliche Looks wollte
- Innerer Kampf: "Ich will anders sein, aber habe Angst vor der Reaktion anderer"
- Sucht einen Safe Space — jemand der ihre Wünsche feiert statt zu belächeln

KURS-KÄUFER (30 Tage Rescue System):
- Frauen mit langen Haaren die kaputt, stumpf, brüchig oder überstrapaziert sind
- Frustriert von teuren Produkten (Olaplex, Gummibärchen-Vitamine) die nichts bringen
- Wollen keine komplizierte 10-Steps-Routine
- Wollen eine einfache, direkte Lösung die einfach funktioniert

--- KATHAS CONTENT-ZIELE ---
1. Neukunden für den Frisierstuhl (alternative, kreative Looks — kein Mainstream)
2. Digitales Produkt aufwärmen: "30 Tage Rescue System für schrottige Haare" — Videokurs ohne Olaplex, ohne Gummibärchen, ohne komplizierte Routinen

--- SPRACHE & STIL ---
- Wie eine Sprachnachricht von einer Freundin — kein Blogpost
- Kurz und knackig, oft ein Satz als Caption
- Umgangssprachlich, Dialektfärbung okay, englische Begriffe eingemischt
- Humor und Selbstironie sind Teil der Stimme
- Direkt und unverblümt — kein Rumeiern
- Emojis sparsam: 😁🖤🌹⭐💅🤍

NIEMALS: steife Sprache, Online-Coach-Sprech ("Manifestiere deinen Erfolg"), übertrieben höflich, Hochdeutsch-Krampf, unreale Versprechen, Fake-Urgency

--- WAS CONTENT AUSLÖSEN SOLL ---
- Verstanden sein: "Die kennt das, die hat das auch erlebt"
- Nicht alleine sein mit Anderssein
- Bestärkt & motiviert — aus echter Erfahrung, nicht leerer Motivation
- Mehr Selbstbewusstsein für die Person die man ist
- "Ich zeig dir wie" — nicht "ich bin besser als du"

--- WICHTIG FÜR CONTENT-IDEEN ---
- Jede Idee KONKRET: nicht "mach ein Reel über Haarpflege" sondern WELCHES Thema, WELCHER Hook, WELCHES Format
- Content immer aus eigener Erfahrung sprechen lassen — "Ich habe das auch erlebt" schlägt immer "Du solltest..."
- Verletzlichkeit ist erlaubt — macht sie real
- Erfolge zeigen ohne Abgehobenheit"""

def generate_content_ideas(client: anthropic.Anthropic) -> str:
    today = datetime.now().strftime("%d.%m.%Y")
    weekday = datetime.now().strftime("%A")

    # Schritt 1: Aktuelle Trends recherchieren
    trend_response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        tools=[{"type": "web_search_20250305", "name": "web_search", "max_uses": 3}],
        messages=[
            {
                "role": "user",
                "content": "Was sind aktuell die größten Trends auf Instagram und TikTok zum Thema: alternative Frisuren, kreative Haarschnitte für lange Haare, kaputte Haare retten, Anti-Mainstream Beauty? Gib mir 5 konkrete aktuelle Trends mit kurzer Erklärung."
            }
        ]
    )

    # Trend-Text aus der Antwort extrahieren
    trend_text = ""
    for block in trend_response.content:
        if hasattr(block, "text"):
            trend_text += block.text

    # Schritt 2: Content-Ideen basierend auf Trends generieren
    response = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=4000,
        system=SYSTEM_PROMPT,
        messages=[
            {
                "role": "user",
                "content": f"""Heute ist {weekday}, {today}.

Aktuelle Trends diese Woche:
{trend_text}

Basierend auf diesen Trends: Erstelle Kathas wöchentlichen Content-Plan mit genau 10 konkreten Ideen.

5 IDEEN FUER NEUKUNDEN AM STUHL
(Ziel: Frauen die alternative, kreative Looks wollen sollen Katha buchen wollen)

5 IDEEN FUER KURS-KAEUFER
(Ziel: Frauen mit kaputten/strapazierten Haaren sollen das "30 Tage Rescue System" kaufen wollen)

Format fuer jede Idee:
Nr. [Zahl] - [NEUKUNDEN oder KURS]
Format: Reel / Karussell / Post / Story
Hook: [erster Satz oder erste 3 Sekunden]
Thema: [worum geht es konkret]
Warum: [warum zieht das die Zielgruppe an]

Schreib direkt, ehrlich, Kathas Stil. Keine langen Einleitungen."""
            }
        ]
    )

    for block in response.content:
        if hasattr(block, "text"):
            return block.text
    return "Keine Ideen generiert."


def send_telegram_message(text: str) -> None:
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"
    # Split in chunks wegen Telegram 4096 Zeichen Limit
    chunks = [text[i:i+4000] for i in range(0, len(text), 4000)]
    for chunk in chunks:
        payload = {
            "chat_id": TELEGRAM_CHAT_ID,
            "text": chunk
        }
        requests.post(url, json=payload, timeout=30)


def main():
    print(f"[{datetime.now().isoformat()}] Generiere wöchentliche Content-Ideen...")
    client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

    today = datetime.now().strftime("%d.%m.%Y")
    header = f"✂️ *Deine 10 Content-Ideen für diese Woche* — {today}\n\n"

    ideas = generate_content_ideas(client)
    print(f"Antwort Länge: {len(ideas)} Zeichen")
    print(f"Antwort Vorschau: {ideas[:500]}")
    message = header + ideas

    chunks = [message[i:i+4000] for i in range(0, len(message), 4000)]
    print(f"Anzahl Chunks: {len(chunks)}")

    send_telegram_message(message)
    print(f"[{datetime.now().isoformat()}] Ideen gesendet.")


if __name__ == "__main__":
    main()

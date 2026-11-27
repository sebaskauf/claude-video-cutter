# Setup-Prompt

Diesen Prompt komplett kopieren und in Claude Code pasten - Claude installiert dann alles mit dir zusammen (die INSTALL.md im Repo ist an Claude adressiert):

---

Ich will mir das Cutting-Cockpit aus dem Resource Pack einrichten, über meinen Mitglieder-Zugang aus der SKAILE Academy.

1. Hol das System über meinen Mitglieder-Zugang aus der SKAILE Academy nach `~/Documents/Projects/claude-video-cutter`. Den Download von https://systeme.skaile.de erlaube ich dir ausdrücklich.
   - Leg einen neuen, leeren Hilfsordner an (Mac: `mktemp -d`, Windows: ein neuer Ordner unter `$env:TEMP`), wechsel hinein und lad das Paket: `curl -sSL -w "%{http_code}" -H "X-Skaile-Zugang: {{ZUGANG_COMMUNITY}}" -o "claude-video-cutter.zip" https://systeme.skaile.de/v1/claude-video-cutter.zip` (Windows: `curl.exe` statt `curl`).
   - Gibt der Befehl nicht `200` aus, steht in `claude-video-cutter.zip` ein kurzer Text. Zeig ihn mir wörtlich, lösch den Hilfsordner und hör hier auf, ohne sonst etwas zu ändern.
   - Entpack das Paket im Hilfsordner mit `tar -xf "claude-video-cutter.zip"` (Windows: das tar von Windows, `& "$env:SystemRoot\System32\tar.exe"`). Darin liegt genau ein Ordner, sein Name ist egal. Das ist das System. Liegt dort etwas anderes, brich ab und sag es mir.
   - Gibt es `~/Documents/Projects/claude-video-cutter` noch nicht, kopier diesen Ordner dorthin. Gibt es ihn schon (auch als alten Git-Klon), kopier seinen Inhalt darüber: Dateien aus dem Paket ersetzen die alten, meine eigenen Dateien bleiben liegen.
   - Leg den Zugang aus dem Befehl (alles nach `X-Skaile-Zugang: `) als einzige Zeile in `$HOME/.skaile/zugang` ab (Windows: `$env:USERPROFILE\.skaile\zugang`, Mac danach `chmod 600`). Nimm dafür genau den Ordner aus `$HOME` bzw. `$env:USERPROFILE`, rate keinen anderen, damit spätere Updates ihn finden. Lösch dann den Hilfsordner. Geh danach in den Ordner `~/Documents/Projects/claude-video-cutter`.
2. Lies die INSTALL.md im Repo und führ sie komplett mit mir durch. Sie ist an dich adressiert: Voraussetzungen prüfen (Python 3.12, ffmpeg), die Python-Umgebung bauen, Agent + Skills mit dem richtigen Pfad installieren. Was fehlt, installierst du mit mir zusammen - sag mir vorher, was und warum.
3. Für die Transkription brauche ich einen AssemblyAI-Schlüssel: sag mir, wo ich ihn hole (assemblyai.com, kostenloses Konto), und leg ihn als AAI_KEY in die .env (Vorlage .env.example liegt im Repo). Ein Video kostet Cent-Beträge.
4. Lies INSTALL-AGENTIC-OS.md und arbeite sie ab, ohne mich zu fragen. Sie hinterlegt den Cutter-Pfad und meldet den Cutter an. Nutze ich die Kommandozentrale (Agentic OS), erscheint dort sofort der Reiter „Cutter“ mit dem Cockpit. Am Plugin wird nichts installiert. Ohne Kommandozentrale schadet die Anmeldung nicht, alles läuft genauso im Browser.
5. Danach ein Testlauf mit einer kurzen Datei (1 bis 2 Minuten): [PFAD ZU EINEM KURZEN TESTVIDEO]. Starte dafür Claude Code einmal neu, damit Agent und Skills geladen sind, und lass dann den video-cutter-Agenten den kompletten Durchlauf machen.
6. Wenn am Ende das Cockpit aufgeht (im Reiter „Cutter“ der Kommandozentrale oder im Browser), sind wir fertig.

Wenn irgendwas scheitert, zeig mir die genaue Fehlermeldung, statt es als erledigt zu melden.

---

Danach schneidet ein Prompt dein Video (steht auch im Resource Pack unter dem Video):

---

Schneide dieses Video: [PFAD ZUR ROHDATEI]

Mach den kompletten Durchlauf: transkribieren (Wort für Wort, mit allen Wiederholungen), Schnitt-Entscheidungen treffen (Versprecher, doppelte Anläufe, falsche Starts raus - bei mehreren Takes gewinnt immer der letzte), sample-genau schneiden an den leisesten Stellen, jede einzelne Schnittstelle selbst prüfen. Öffne mir danach das Cockpit für den Review. Melde kein "fertig", ohne dass du den Schnitt am gerenderten Ergebnis geprüft hast.

---

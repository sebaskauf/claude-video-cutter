# INSTALL-AGENTIC-OS.md: Video-Cutter und Agentic OS

> **An Claude:** Diese Datei ist an dich adressiert. Lies sie ganz, bevor du
> etwas tust. Kurz: Am Agentic-OS-Plugin wird nichts geladen, gebaut,
> kopiert oder ersetzt. Das Cut-Cockpit läuft immer im Browser.

## Was gilt

- **Kommandozentrale (aktuelle Fassung, Kennung `agentic-os-claude`).** Sie
  hat keinen CUTTER-Reiter. Das Cut-Cockpit öffnet sich im Browser auf
  `127.0.0.1:8766`. Den Agenten `video-cutter` startet dein User dort über
  „Neuer Chat“, Gruppe „Agenten“.
- **Alte Terminal-Fassung (Kennung `agentic-os`).** Sie wird nicht mehr
  ausgeliefert. Lade sie nicht, bau sie nicht aus dem Quellcode und ersetz
  keine Datei in `.obsidian/plugins/agentic-os/` oder
  `.obsidian/plugins/agentic-os-claude/`. Hat dein User sie noch, zeigt ihr
  eingebauter CUTTER-Reiter den Cutter nach Schritt 1. Empfiehl ihm trotzdem
  den Umstieg auf die Kommandozentrale (Prompt aus „System 2: Dein Agentic OS“
  bzw. „Phase 4 · 3. Deine Kommandozentrale“).
- Lad nichts aus `github.com/sebaskauf/agentic-os/releases` herunter. Diese
  Datei braucht keinen Download.

## Schritt 1: Cutter-Pfad hinterlegen

Eine Zeile mit dem absoluten Pfad dieses Repos. Das ändert nichts am Plugin
und schadet keiner Fassung:

```bash
echo "$(pwd)" > ~/.claude-video-cutter-path
cat ~/.claude-video-cutter-path
```

Unter Windows (Git Bash) statt `pwd` den Befehl `pwd -W` nehmen, damit der
Pfad als `C:/…` drinsteht.

## Schritt 2: Deinem User sagen, wo er was findet

Sag ihm in höchstens drei Sätzen:

1. Das Cut-Cockpit öffnet sich nach jedem Schnitt im Browser
   (`127.0.0.1:8766`), auch wenn er in der Kommandozentrale arbeitet.
2. Einen Schnitt startet er in der Kommandozentrale über „Neuer Chat“ →
   Agent `video-cutter`, ohne Kommandozentrale in Claude Code mit
   „Schneide dieses Video: <Pfad>“.
3. Nur falls er noch die alte Terminal-Fassung hat: Nach einem Neuladen von
   Obsidian zeigt ihr CUTTER-Reiter den Cutter. Neue Funktionen kommen nur
   noch in die Kommandozentrale.

Mehr ist hier nicht zu tun.

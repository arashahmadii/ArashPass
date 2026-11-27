# ArashPass 🔐

**ArashPass** ist ein lokaler, deutschsprachiger Desktop-Passwortmanager als Lernprojekt für die Umschulung zum Fachinformatiker für Anwendungsentwicklung (FIAE).

## Funktionen

- Benutzerregistrierung und Anmeldung mit Master-Passwort
- Passwort-Hashing mit Argon2
- Ableitung des Verschlüsselungsschlüssels mit Scrypt und individuellem Salt
- Verschlüsselung gespeicherter Website-Passwörter mit Fernet
- Passwörter hinzufügen, anzeigen, bearbeiten, löschen und suchen
- Sicherer Passwortgenerator mit `secrets`
- Desktop-Oberfläche mit CustomTkinter

## Voraussetzungen

Python 3.13 unter Windows (andere Python-Versionen wurden nicht vollständig getestet).

## Installation und Start

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

Das Bild `assets/welcome.png` und das Fenster-Icon `assets/arashpass.ico` müssen zusammen mit `main.py` im Projekt vorhanden sein.

## Datenhaltung

Die SQLite-Datenbank wird unter `%LOCALAPPDATA%\ArashPass\arashpass.db` **außerhalb des Quellcode-Verzeichnisses** gespeichert und beim ersten Start angelegt. Die Datenbank sowie reale Zugangsdaten **dürfen nicht auf GitHub hochgeladen werden**.

## Sicherheitshinweise

Dieses Projekt dient Lern- und Demonstrationszwecken und wurde **nicht umfassend sicherheitsauditiert**. Bitte keine echten oder geschäftskritischen Passwörter damit verwalten. Nur Website-Passwörter sind verschlüsselt gespeichert; Website-Namen und Benutzernamen liegen derzeit unverschlüsselt vor. Bei Verlust des Master-Passworts gibt es keine Wiederherstellungsfunktion.

## Entwickelt von

[Arash Ahmadi](https://github.com/arashahmadii)

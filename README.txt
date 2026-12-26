DAS LETZTE FASS — WEBAPP
=======================
Diese kleine statische Website besteht aus index.html, app.js, data.js und qr.js.
Nur den Inhalt dieses Ordners veröffentlichen. Keine Rollen oder Auflösung-PDFs hochladen.

GitHub Pages:
1. Neues Repository mit beliebigem Namen, z.B. eichenbrueck-krimidinner, erstellen.
2. Die Dateien dieses Ordners hochladen (index.html muss im Hauptordner liegen).
3. Settings > Pages > Source: Deploy from a branch; main / (root); Save.
4. Nach dem Deployment die von GitHub angezeigte Website öffnen.
5. In der Website "QR-Bogen" wählen und drucken. Die QR-Codes enthalten die tatsächliche
   Website-Adresse und verlinken auf die einzelnen Audiobeiträge. Karten nach Runde verteilen.
6. Mit einem Smartphone einen QR scannen; der Beitrag ist über eine gewollte Bestätigung
   aufrufbar. Die Abschlussaufnahme erst nach Abstimmung öffnen.

Lokal: index.html im Browser öffnen; Audio-Vorlesen und Spiel funktionieren grundsätzlich
auch per Datei. Auf einem Computer alternativ im Ordner: python3 -m http.server 8000
und http://localhost:8000 öffnen. QR-Links mit localhost sind nicht für andere Handys geeignet.
Eine erreichbare HTTPS-Hosting-Adresse ist für QR-Codes mit mehreren Handys am einfachsten.

AUDIO: Vorlesefunktion via Web Speech API; verfügbare deutsche Stimmen werden unterschiedlich
zugewiesen. Abhängig von Gerät, Browser und deren Sprachpaketen. Keine vorproduzierten MP3/WAV.
Falls die Sprachausgabe nicht funktioniert, Texte per Schaltfläche anzeigen oder gedruckte
Vorlesekarten verwenden. Auf iOS Safari die Lautstärke prüfen und den Play-Knopf antippen.

Die App hat keine Serveranbindung; Fortschritt und Abstimmung sind pro Browser lokal
gespeichert. Auf einem gemeinsamen Smartphone abstimmen; QR-Aufrufe auf anderen Geräten
synchronisieren nicht. Nicht in Quelltext oder data.js nachsehen. Rundengates und PINs sind
Spielregeln und dienen nur zur Vermeidung versehentlicher Spoiler, keine Verschlüsselung.

QR-Bibliothek: mitgelieferte MIT-lizenzierte QRCode-for-JavaScript-Bibliothek.

# Security

Hier houdt het team bij welke beveiligingsproblemen er gevonden zijn en wat ermee gebeurd is.
Bij elke grote wijziging kijkt de security-agent de code na.

**Ernst:** kritiek (meteen oplossen) · hoog (oplossen voor de commit) · middel · laag

## Wat we standaard doen

| Maatregel | Waarom |
|---|---|
| Geen wachtwoorden in de code: die staan in `.env`, en `.env` gaat nooit naar GitHub | Zodat niemand je wachtwoord kan zien |
| Geen beelden, data of AI-modellen in git (zie `.gitignore`) | Te groot, en de data is niet van ons |
| De databank is alleen bereikbaar vanaf je eigen pc | Zodat niemand op je netwerk erin kan |
| Het downloadscript controleert de vingerafdruk (SHA256) van de zip | Zodat we zeker het echte bestand hebben, en geen vervalste versie |
| Bij het uitpakken gebruiken we alleen de bestandsnaam | Zodat een kwaadaardige zip met `../` niets buiten de map kan schrijven |

## Bevindingen

| Nr | Ernst | Wat is het probleem? | Wat doen we eraan? | Status |
|---|---|---|---|---|
| S-001 | middel | `--force` in het oude downloadscript kon per ongeluk eigen mappen wissen. | De optie `--force` is geschrapt bij het vereenvoudigen. | opgelost |
| S-002 | laag | `postgres:17` is geen vaste versie: Docker kan later een iets andere versie ophalen. | Later vastzetten op een exacte versie. Niet dringend. | open |
| S-003 | laag | `.env.example` had een voorbeeldwachtwoord dat mensen zouden kunnen laten staan. | Het wachtwoord is nu leeg, dan weigert Docker te starten tot je er zelf een invult. | opgelost |
| S-004 | laag | Lokale Claude-instellingen (`.claude/settings.local.json`) konden per ongeluk op GitHub komen. | Toegevoegd aan `.gitignore`. | opgelost |
| S-005 | laag | Het oude script controleerde niet of een doorverwijzing ook via HTTPS ging. | Niet meer nodig: de vingerafdruk-check vangt elk fout bestand op. Check geschrapt bij het vereenvoudigen. | opgelost |
| S-006 | laag | De ingekorte `.gitignore` negeert varianten als `.env.local` en modelbestanden `*.pth` / `*.safetensors` niet meer. Zo'n bestand kan per ongeluk op GitHub komen. | Die regels staan terug in `.gitignore`. | opgelost |

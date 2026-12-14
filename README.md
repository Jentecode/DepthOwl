# DepthOwl 🦉

Je geeft DepthOwl dronebeelden, en het vertelt je wat erop staat, waar, en hoe ver weg. Ook als het mistig of donker is.

Een uil ziet diepte en ziet in het donker. Dit project probeert hetzelfde.

## Wat doet het?

1. **Beelden binnenhalen** van drones (de VisDrone-dataset).
2. **Objecten herkennen**: personen, auto's, fietsen … met een AI-model (YOLO).
3. **Analyseren**: tellingen, drukke plekken, bewegingen.
4. **Testen bij slecht zicht**: hoe goed werkt het bij mist, regen of duisternis?
5. **Afstand schatten**: hoe ver staat elk object van de camera?
6. **Tonen** in een dashboard.

Alleen voor civiel gebruik: verkeer, drukte, zoeken en redden.

## Status

🟢 **Fase 0 – Fundament**: de beelden downloaden en de databank opstarten werkt.
⚪ De rest (herkennen, analyses, dashboard) volgt fase per fase. Zie [`docs/BACKLOG.md`](docs/BACKLOG.md).

## Snel starten (Windows)

Nodig: Python 3.11+, [Docker Desktop](https://www.docker.com/products/docker-desktop/) en Git.

```powershell
# 1. Project ophalen en installeren
git clone https://github.com/Jentecode/DepthOwl.git
cd DepthOwl
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"

# 2. Instellingen: kopieer het sjabloon en vul een wachtwoord in bij POSTGRES_PASSWORD
Copy-Item .env.example .env

# 3. Databank starten
docker compose up -d

# 4. 50 dronebeelden downloaden (82 MB)
python -m depthowl.data.download_visdrone

# 5. Controleren of alles werkt
pytest
```

## Gemaakt met een AI-team

Dit project is gebouwd door een klein team van AI-agents (teamleader, developer, security), aangestuurd door mij. Alle beslissingen staan in [`docs/BESLISSINGEN.md`](docs/BESLISSINGEN.md). Een security-agent kijkt elke wijziging na.

## Veiligheid

- Geen wachtwoorden in de code: die staan in een lokaal `.env`-bestand dat nooit naar GitHub gaat.
- Geen beelden, data of AI-modellen in de repo.
- De databank is alleen bereikbaar vanaf je eigen pc.
- Het downloadscript controleert de vingerafdruk (SHA256) van de dataset, zodat je zeker het echte bestand hebt.

## Bronnen en licentie

**Data:** [VisDrone](https://github.com/VisDrone/VisDrone-Dataset) (AISKYEYE-team, Tianjin University). De beelden zitten niet in deze repo; het script downloadt ze. De officiële repo vermeldt geen licentie; kopieën op Hugging Face vermelden CC BY-SA 3.0.

> P. Zhu, L. Wen, D. Du, X. Bian, H. Fan, Q. Hu en H. Ling, "Detection and tracking meet drones challenge", *IEEE TPAMI*, 44(11):7380–7399, 2021.

**Code:** © 2026 Jentecode. Alle rechten voorbehouden.

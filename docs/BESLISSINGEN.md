# Beslissingen

Formaat: datum – beslissing – wie (eigenaar / team) – reden.

- **2026-12-14 – Dataset: VisDrone, via downloadscript** – eigenaar. De dataset wordt gedeeld onder CC BY-SA 3.0 (volgens de datasetkaart op Hugging Face). Gevolgen: bronvermelding in de README, beelden en annotaties niet in de repo zetten (ook omdat ze ongeveer 2 GB groot zijn), alleen een script dat ze downloadt. Het team controleert bij de start de licentietekst in de officiële repo `github.com/VisDrone/VisDrone-Dataset` en meldt het aan de eigenaar als die afwijkt.
- **2026-12-14 – Databank: PostgreSQL** – eigenaar. Bouwt verder op de SQL-kennis van school en wordt veel gebruikt in bedrijven. Draait in Docker.
- **2026-12-14 – Orkestratie: Apache Airflow** – eigenaar. Komt het vaakst voor in vacatures voor data engineers. Draait in Docker.
- **2026-12-14 – Dashboard: Streamlit** – eigenaar. Een dashboard in pure Python, zonder webontwikkeling.
- **2026-12-14 – GPU: AMD Radeon RX 9070 via ROCm/PyTorch op Windows** – eigenaar. Alles moet ook op CPU werken als fallback.
- **2026-12-14 – Repo: publiek op GitHub** – eigenaar.
- **2026-12-14 – Projectnaam: DepthOwl** – eigenaar. Bij een websearch werd geen bestaand project met die naam gevonden. Omdat "depth" in computer vision op diepteschatting wijst, is diepteschatting toegevoegd als fase 6.
- **2026-12-14 – Licentiecontrole VisDrone** – team. De officiële repo `github.com/VisDrone/VisDrone-Dataset` bevat geen licentiebestand en de README vermeldt geen licentie (alleen een citatie). Dat wijkt af van de Hugging Face-kaart (CC BY-SA 3.0), dus voorgelegd aan de eigenaar. Werk gaat door, omdat er alleen lokaal gedownload wordt en niets herverdeeld.
- **2026-12-14 – Downloadbron: Ultralytics-mirror op GitHub Releases** – team. De officiële downloads staan op Google Drive en Baidu, die moeilijk betrouwbaar te scripten zijn. De mirror levert dezelfde VisDrone2019-DET-zip; het script controleert een vaste SHA256-hash.
- **2026-12-14 – Sample: VisDrone2019-DET valset, standaard 50 beelden** – team. 82 MB in plaats van 1,4 GB (trainset), en mét annotaties, nodig voor de evaluatie in fase 3. Met `--max-images 0` krijg je alle 548 beelden.
- **2026-12-14 – Projectstructuur: src-layout met `pyproject.toml`, geen runtime-dependencies in fase 0** – team. Standaard Python-opzet; YOLO, OpenCV en torch (ROCm) komen pas in fase 2.
- **2026-12-14 – PostgreSQL 17 in Docker, alleen op 127.0.0.1, wachtwoord verplicht via `.env`** – team. Veilige standaard; de databank is niet bereikbaar vanaf het netwerk.
- **2026-12-14 – Lokale git-repo met branch `fase-0/fundament`** – team. Er bestaat nog geen DepthOwl-repo op GitHub; aanmaken/publiceren is een vraag voor de eigenaar.
- **2026-12-14 – GitHub: publieke repo `Jentecode/DepthOwl`, branch `fase-0/fundament`** – eigenaar. Pushen pas nadat de eigenaar de uitleg van fase 0 gekregen en goedgekeurd heeft.
- **2026-12-14 – Geen open-sourcelicentie voor de code** – eigenaar (geen MIT). Er komt geen `LICENSE`-bestand; de README vermeldt "Alle rechten voorbehouden". Mensen mogen de code bekijken (en via GitHub forken), maar niet hergebruiken. Aandachtspunt fase 2: Ultralytics YOLO is AGPL-3.0, dat moet dan nagekeken worden.
- **2026-12-14 – Werkwijze: eerst uitleg, dan pas bouwen** – eigenaar. Elke fase wordt eerst stap voor stap uitgelegd (één onderwerp per keer). Het team bouwt, en de eigenaar keurt pas goed (en er wordt pas gepusht) als die het kan navertellen.
- **2026-12-14 – Leer-documenten privé in `notities/`** – eigenaar. Uitleg, rondleiding, logboek en vragen staan alleen lokaal (in `.gitignore`), niet in de publieke repo.
- **2026-12-14 – Agents specifiek gemaakt voor DepthOwl** – eigenaar. Developer en security kregen een sectie "DepthOwl-specifiek"; de ideeën-scout richt zich nu op analyses, robuustheid, diepte, dashboard en portfolio-waarde.

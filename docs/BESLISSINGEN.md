# Beslissingen

Elke belangrijke keuze, wie ze nam en waarom. Nieuwste onderaan.

| Datum | Beslissing | Wie | Waarom |
|---|---|---|---|
| 14/12/2026 | Dataset: **VisDrone**, via een downloadscript | eigenaar | Gratis dronebeelden met de juiste antwoorden erbij. De beelden zelf komen niet in de repo. |
| 14/12/2026 | Databank: **PostgreSQL** (in Docker) | eigenaar | Bouwt verder op SQL van school en wordt veel gebruikt in bedrijven. |
| 14/12/2026 | Pipeline-planner: **Apache Airflow** (in Docker) | eigenaar | Staat het vaakst in vacatures voor data engineers. |
| 14/12/2026 | Dashboard: **Streamlit** | eigenaar | Een dashboard in gewoon Python, zonder webontwikkeling. |
| 14/12/2026 | GPU: **AMD Radeon RX 9070** via ROCm, met CPU als reserve | eigenaar | Dat is de pc van de eigenaar. Alles moet ook zonder GPU werken. |
| 14/12/2026 | Naam: **DepthOwl** | eigenaar | Een uil ziet diepte en in het donker. Daarom kwam diepteschatting erbij (fase 6). |
| 14/12/2026 | Licentie VisDrone nagekeken | team | De officiële repo vermeldt geen licentie; kopieën op Hugging Face zeggen CC BY-SA 3.0. We downloaden alleen lokaal en delen de data niet. |
| 14/12/2026 | Download via de **kopie van Ultralytics** op GitHub | team | De officiële links (Google Drive, Baidu) zijn moeilijk automatisch te downloaden. Het script controleert de vingerafdruk. |
| 14/12/2026 | Voorlopig **50 beelden** uit de valset (82 MB) | team | Klein genoeg om snel te testen, en met de juiste antwoorden erbij voor fase 3. |
| 14/12/2026 | Repo **publiek** op GitHub: `Jentecode/DepthOwl` | eigenaar | Het is een cv-project. |
| 14/12/2026 | **Geen open-sourcelicentie**: alle rechten voorbehouden | eigenaar | Mensen mogen kijken, niet hergebruiken. Let op in fase 2: YOLO valt onder AGPL. |
| 14/12/2026 | Werkwijze: **eerst uitleg, dan bouwen** | eigenaar | De eigenaar wil alles zelf kunnen uitleggen. |
| 14/12/2026 | Leer-notities **privé** in `notities/` | eigenaar | Horen niet in een publieke cv-repo. |
| 14/12/2026 | Agents afgestemd op DepthOwl | eigenaar | Algemene agents waren te vaag. |
| 14/12/2026 | **Alles eenvoudig houden**, ook voor beginners | eigenaar | Elke lezer moet elk bestand begrijpen. Het downloadscript ging van 253 naar 82 regels. |
| 14/12/2026 | Branchnamen professioneel: `feature/`, `fix/`, `refactor/`, `docs/` + Engelse naam | eigenaar | Zo werken de meeste bedrijven; het ziet er netjes uit op GitHub. |
| 14/12/2026 | Security-bevindingen privé in `notities/`; README krijgt een kort blok "Veiligheid" | eigenaar | De lijst met bevindingen is intern werk en zegt weinig voor een lezer. |

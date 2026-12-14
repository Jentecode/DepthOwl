# Backlog – DepthOwl

Status: `todo` / `bezig` / `review` / `klaar` / `geblokkeerd`
`[EIGENAAR]` = de eigenaar doet of ontwerpt dit zelf (team bereidt voor)

## Fase 0 – Fundament
- [klaar] Repo-structuur, README, `.gitignore`, `.env.example`, Docker Compose-skelet
- [klaar] Script dat een klein sample van VisDrone downloadt (na goedkeuring licentie)
- [klaar] Testopzet (pytest) + één test die slaagt (22 tests)
- [klaar] Uitleg van de architectuur (privé notities)
- [todo] Docker-image van PostgreSQL vastpinnen op versie + digest (security S-002, laag)
- [review] Repo op GitHub zetten (wacht op akkoord van de eigenaar na de uitleg)

## Fase 1 – Ingestie (raw → bronze)
- [todo] Video's en beelden inlezen, frames extraheren met een instelbare frame rate
- [todo] Metadata per frame opslaan (bron, tijdstip, resolutie) in Parquet
- [todo] Datakwaliteitscontroles: kapotte bestanden, dubbele frames, ontbrekende metadata

## Fase 2 – Detectie (bronze → silver)
- [todo] Voorgetraind YOLO-model op de frames, detecties opslaan (klasse, box, zekerheid)
- [todo] Mapping van modelklassen naar projectklassen (persoon, auto, fiets, bus …)
- [todo] `[EIGENAAR]` Datamodel van de detectietabel mee ontwerpen

## Fase 3 – Evaluatie
- [todo] Detecties vergelijken met de ground truth van VisDrone (precision, recall, mAP)
- [todo] Rapport: waar faalt het model (kleine objecten, drukte, hoeken)?

## Fase 4 – Analyses (silver → gold)
- [todo] Tellingen per klasse per video en per tijdsvenster
- [todo] Heatmaps: waar bevinden objecten zich het vaakst?
- [todo] Object tracking (bv. ByteTrack) → trajecten en snelheden
- [todo] `[EIGENAAR]` Kiezen welke analyses het meest interessant zijn voor het dashboard

## Fase 5 – Robuustheid ("zien door slecht zicht")
- [todo] Synthetische mist, regen, duisternis en bewegingsonscherpte toevoegen aan beelden
- [todo] Meten hoeveel de detectie achteruitgaat per conditie en sterkte
- [todo] Testen of voorbewerking (bv. dehazing, contrastverbetering) helpt
- [todo] Grafiek: detectiekwaliteit vs. zichtbaarheid

## Fase 6 – Diepteschatting ("de diepte van de uil")
- [todo] Onderzoek: welke modellen voor diepteschatting met één camera zijn geschikt (bv. YOLO26-Depth, Depth Anything)? Vergelijk licentie, snelheid op CPU/AMD-GPU en kwaliteit. Resultaat in `BESLISSINGEN.md`.
- [todo] Dieptekaart per frame berekenen en opslaan (silver-laag)
- [todo] Per detectie de geschatte afstand tot de camera koppelen aan de detectietabel
- [todo] Testen hoe betrouwbaar diepteschatting is vanuit een dronehoek. Deze modellen zijn vaak getraind op beelden vanop de grond, dus dat kan tegenvallen. Rapporteer eerlijk wat werkt en wat niet.
- [todo] Combineren met fase 5: hoe gaat diepteschatting achteruit bij mist en duisternis?
- [todo] `[EIGENAAR]` Kiezen hoe de diepte zichtbaar wordt in het dashboard (dieptekaart, 3D-weergave, afstand per object …)

## Fase 7 – Orkestratie en dashboard
- [todo] Airflow-pipeline (DAG) die alle stappen aan elkaar koppelt
- [todo] Streamlit-dashboard: video kiezen, detecties bekijken, heatmaps, robuustheid, diepte
- [todo] Alles start met één commando (`docker compose up`)

## Fase 8 – Verbeteren (optioneel)
- [todo] Model fine-tunen op VisDrone (vraagt mogelijk een GPU → eerst vragen aan eigenaar)
- [todo] Voor/na-vergelijking in het dashboard

## Fase 9 – Portfolio
- [todo] README met demo-GIF, architectuurschema en resultaten
- [todo] Sectie "Hoe dit gebouwd is": rol van de eigenaar vs. het AI-team

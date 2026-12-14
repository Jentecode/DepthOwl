# Security-bevindingen

Formaat: prioriteit – waar – probleem – risico – oplossing – status.

## Review fase 0 – fundament (2026-12-14)

Gereviewd: alle niet-gecommitte bestanden (pyproject.toml, README.md, .gitignore, .env.example, docker-compose.yml, src/depthowl/**, tests/**, data/**/.gitkeep, models/.gitkeep).
Uitgevoerd: `pytest -q` (17 geslaagd), `pip-audit` in `.venv` (geen bekende kwetsbaarheden), grep-secret-scan (geen geheimen gevonden), `git check-ignore` op .env, data, zip, .part, *.pt/.onnx, models/.

**Conclusie: geen bevindingen met prioriteit kritiek of hoog. De commit is niet geblokkeerd.**

Wat goed zit: vaste HTTPS-URL + SHA256-pin + groottelimiet bij download; download via `.part` dat bij elke fout verwijderd wordt; elke zip-entry gecontroleerd op absolute paden, `..`, drive-letters en symlinks; allowlist (`<root>/images/*.jpg`, `<root>/annotations/*.txt`); limiet op uitgepakte grootte (zipfile leest niet meer dan de opgegeven `file_size`); doelpad na `resolve()` binnen de uitvoermap; PostgreSQL alleen op 127.0.0.1 en wachtwoord verplicht via `.env`; `.env`, data, archieven en modelgewichten worden genegeerd door git.

### S-001 – middel – `--force` verwijdert mappen buiten de dataset
- **Waar:** src/depthowl/data/download_visdrone.py:206-208 (in combinatie met `--out`, regel 183 en 198)
- **Probleem:** met `--force` doet het script `shutil.rmtree(out_dir / "images")` en `shutil.rmtree(out_dir / "annotations")` voor élke `--out`, zonder te controleren dat het om een DepthOwl/VisDrone-map gaat, en vóór de download/verificatie geslaagd is. Lokaal nagespeeld: `--out /tmp/x --force` met een eigen `images/vakantie.jpg` en `annotations/notes.txt` → beide mappen volledig gewist, terwijl de download daarna mislukte (exit 1).
- **Risico:** geen aanval van buitenaf (alleen de gebruiker zelf kiest `--out`), maar een tikfout zoals `--out ~` of `--out C:\Users\naam` wist recursief een bestaande `images`- of `annotations`-map van de gebruiker. Ook bij een mislukte download is de oude data al weg.
- **Oplossing:** (1) bij `--force` alleen wissen als de map een marker bevat die het script zelf schrijft (bv. `.depthowl-visdrone`) of als `out_dir` binnen `get_raw_dir()` ligt, anders weigeren met een duidelijke fout; (2) pas wissen nadat het zip-bestand geverifieerd is (eerst uitpakken naar een tijdelijke map naast `out_dir`, daarna vervangen); (3) alleen bestanden met de toegelaten extensies verwijderen i.p.v. `rmtree`. Test toevoegen die dit gedrag vastlegt.
- **Status:** opgelost – `--force` wist alleen nog als de uitvoermap de marker `.depthowl-visdrone` bevat (die het script na een geslaagde uitpak schrijft), weigert anders zonder iets te wissen, en wist pas na de SHA256-verificatie van het zip; vastgelegd in 3 tests.

### S-002 – laag – Docker-image niet vastgepind
- **Waar:** docker-compose.yml:7 (`image: postgres:17`)
- **Probleem:** de tag `17` is zwevend: elke `docker compose pull` kan een andere build ophalen.
- **Risico:** niet-reproduceerbare builds; bij een gecompromitteerde of foute upstream-image wordt die zonder review overgenomen.
- **Oplossing:** pin op een minor-versie en liefst op digest, bv. `postgres:17.x@sha256:<digest>` (digest opvragen met `docker buildx imagetools inspect postgres:17.x`), en bijwerken via een bewuste wijziging.
- **Status:** open

### S-003 – laag – Placeholder-wachtwoord wordt aanvaard
- **Waar:** .env.example:6 (`POSTGRES_PASSWORD=verander-mij`), docker-compose.yml:11
- **Probleem:** wie `.env.example` kopieert zonder te wijzigen, start PostgreSQL met het publiek bekende wachtwoord `verander-mij`; de `:?`-controle eist alleen dat de variabele niet leeg is.
- **Risico:** beperkt, want de poort is alleen aan 127.0.0.1 gebonden; wel een zwak wachtwoord als de poortbinding later verandert of een ander lokaal proces/container de databank bereikt.
- **Oplossing:** de waarde in `.env.example` leeg laten (`POSTGRES_PASSWORD=`), zodat Compose weigert te starten tot er een eigen wachtwoord staat; in de README een commando tonen om een sterk wachtwoord te genereren (bv. `python -c "import secrets; print(secrets.token_urlsafe(24))"`).
- **Status:** opgelost – `POSTGRES_PASSWORD=` is leeg in `.env.example` (Compose weigert dan te starten) en `.env.example` toont in commentaar hoe je met `secrets.token_urlsafe(24)` een sterk wachtwoord maakt.

### S-004 – laag – Lokale Claude-instellingen niet in .gitignore
- **Waar:** .gitignore (ontbreekt); de map `.claude/` staat al in git (`.claude/agents/*.md`)
- **Probleem:** `git check-ignore .claude/settings.local.json` → niet genegeerd. Dat bestand bevat lokale, persoonlijke instellingen (toegelaten commando's, paden, soms tokens in env-sectie).
- **Risico:** per ongeluk meecommitten van lokale config of geheimen in een publieke repo.
- **Oplossing:** `.claude/settings.local.json` toevoegen aan `.gitignore`.
- **Status:** opgelost – `.claude/settings.local.json` staat in `.gitignore`.

### S-005 – laag (info) – Redirects bij download niet beperkt tot HTTPS
- **Waar:** src/depthowl/data/download_visdrone.py:70-75
- **Probleem:** de HTTPS-check gebeurt alleen op de begin-URL; `urllib.request.urlopen` volgt redirects (GitHub Releases stuurt door naar een andere host) en zou ook een redirect naar `http://` volgen.
- **Risico:** zeer klein: de SHA256-pin (regel 82) vangt elke gewijzigde inhoud op vóór het uitpakken. Hooguit kan een netwerkaanvaller de download laten mislukken.
- **Oplossing:** optioneel na de download `response.geturl()` controleren op `https://`, of een eigen `HTTPRedirectHandler` die niet-HTTPS-redirects weigert. Geen blokkerende actie nodig.
- **Status:** opgelost – `download()` controleert na `urlopen` dat `response.geturl()` nog met `https://` begint en weigert anders (met test voor http- en https-redirect).

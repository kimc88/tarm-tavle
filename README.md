# Tarm-tavlen

Fuld elpris for de næste 8 timer (Tarm Elværk), benzinpris fra OK Skjern og vejrudsigt for Tarm. Siden virker på iPad og iPhone og opdaterer sig selv hvert kvarter. Alt hentes fra nettet, så den kræver intet fra hjemmenetværket.

## Sådan lægger du den på nettet (gratis, ca. 10 minutter)

1. Log ind på github.com og opret et nyt repository, f.eks. `tarm-tavle`. Vælg **Public**.
2. Klik **uploading an existing file**, og træk **alle** filerne og mapperne fra zip-filen ind (også mappen `.github` og `scripts`).
   - Mappen `.github` er skjult på Mac. Tryk Cmd+Shift+. i Finder for at se den.
   - Hvis upload af mapper driller: opret filen manuelt med **Add file → Create new file** og navnet `.github/workflows/opdater-data.yml`, og indsæt indholdet.
3. Gå til **Settings → Pages**. Under *Build and deployment* vælger du *Deploy from a branch*, branch `main` og mappe `/ (root)`. Tryk **Save**.
4. Gå til **Settings → Actions → General**. Under *Workflow permissions* vælger du **Read and write permissions** og trykker **Save**.
5. Gå til fanen **Actions**, vælg *Opdater benzinpris og nettarif* og tryk **Run workflow** én gang for at starte den.
6. Efter et par minutter ligger siden på `https://DIT-BRUGERNAVN.github.io/tarm-tavle/`.

## På iPad og iPhone

Åbn adressen i **Safari**, tryk på Del-knappen og vælg **Føj til hjemmeskærm**. Så starter den i fuld skærm som en app med eget ikon.

## Hvad kommer hvorfra

| Data | Kilde | Hentes af |
|---|---|---|
| Fuld elpris pr. kvarter, Tarm Elværk Net (C-kunde) + Samstrøm REN SPOT | Strømligning (stromligning.dk) | iPad/iPhone direkte, hvert kvarter |
| Reserve, hvis Strømligning ikke svarer: spotpris DK1 | elprisenligenu.dk + egen beregning | iPad/iPhone direkte |
| Vejr for Tarm | Open-Meteo med DMI's HARMONIE-model (`dmi_seamless`) | iPad/iPhone direkte, hvert kvarter |
| Benzinpris, OK Farverivej 7, Skjern | OKs offentlige pris-API | GitHub Actions hvert kvarter → `data.json` |
| Nettarif Tarm Elværk Net A/S (til reserveberegningen) | Energi Data Service | GitHub Actions → `data.json` |

## Elprisen

Prisen er alt pr. kWh for en husstand hos Tarm Elværk: spotpris + elselskabets tillæg (Samstrøm REN SPOT: 5,6 øre) + Tarm Elværk Nets nettarif + Energinets tariffer + elafgift, plus 25 % moms. Faste månedlige abonnementer er ikke med.
Samstrøm er Tarm Elværks elselskab (ejet sammen med bl.a. Energi Ikast og Videbæk Elværk). Har forældrene et andet Samstrøm-produkt (REN SPAR eller Grøn profil), kan det vælges under **Indstillinger og kilder** nederst på siden. Valget huskes på hver enhed.

## Godt at vide

- GitHub kører kvarters-jobbet så tæt på hvert kvarter, som de kan. Det kan godt blive forsinket nogle minutter.
- GitHub sætter planlagte jobs på pause i et repository, hvor der ikke er sket noget i 60 dage. Så får du en mail og kan slå det til igen med ét klik under Actions.

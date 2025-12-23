# HeatRisk — interaktīvs karstuma viļņu riska novērtēšanas un vizualizācijas rīks

Dash lietotne karstuma viļņu indikatoru vizualizācijai Latvijas teritorijā:
- HWdays (EuroHEAT)
- HWI (xclim) ar brīdinājuma līmeņiem: yellow / orange / red

## Prasības
- Python 3.10+
- Datu faili mapē `data/` (skat. `data/README.md`)

## Uzstādīšana
```bash
pip install -r requirements.txt
```
## Palaišana
```bash
python3 -m app.app
```
Atver pārlūkā: http://127.0.0.1:8050
## Dati
NetCDF faili netiek glabāti repozitorijā. Skat. `data/README.md`

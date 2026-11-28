# Oglasna tabla IMI → Telegram

Na svakih 15 minuta proverava https://imi.pmf.kg.ac.rs/oglasna-tabla i šalje ti na Telegram
samo oglase koji su bitni za tebe: tvoji predmeti, rasporedi, rokovi, prakse, događaji, stipendije...
Ne šalje odbrane radova, oglase samo za Matematiku i oglase drugih predmeta.

Radi besplatno na GitHub Actions, računar ne mora da bude uključen.

## Fajlovi

| Fajl | Šta je |
|---|---|
| `config.py` | **Tvoja podešavanja**: predmeti, nastavnici, šta se izbacuje. Ovo menjaš. |
| `filter.py` | Logika koja odlučuje da li je oglas bitan |
| `ostali_predmeti.json` | ~200 naziva drugih predmeta, izvučeno iz istorije oglasa |
| `bot.py` | Čita RSS i šalje na Telegram |
| `.github/workflows/oglasi.yml` | Pokreće bota na svakih 15 min |
| `oglasi.json`, `scrape_oglasi.py`, `test_filter.py` | Istorija svih oglasa od 2008, skripta koja ju je skinula, i test filtera (nisu potrebni za rad bota) |

## Podešavanje (jednom, ~10 minuta)

### 1. Napravi Telegram bota
1. U Telegramu otvori **@BotFather**, pošalji `/newbot`, izaberi ime (npr. „IMI oglasi").
2. Dobićeš **token** oblika `123456789:AAH...`. Sačuvaj ga, to je lozinka bota, nikome ga ne daj.
3. Otvori svog novog bota i pošalji mu bilo koju poruku (npr. „zdravo").
4. U browseru otvori `https://api.telegram.org/bot<TOKEN>/getUpdates` (zameni `<TOKEN>`).
   Nađi `"chat":{"id":123456789` i taj broj je tvoj **chat id**.

### 2. Napravi GitHub repozitorijum
1. Na https://github.com/new napravi repo (npr. `imi-oglasi`).
   - **Public**: GitHub Actions je potpuno besplatan. Videće se samo tvoja lista predmeta, token je skriven.
   - **Private**: besplatno je 2000 minuta mesečno, a provera na 15 min troši oko 2900.
     Ako hoćeš private, u `oglasi.yml` promeni `*/15` u `*/30`.
2. Klikni **uploading an existing file** i prevuci sve fajlove iz ovog foldera, **uključujući folder `.github`**.
   (Ako `.github` ne može da se prevuče, napravi fajl ručno: *Add file → Create new file*,
   ime `.github/workflows/oglasi.yml`, i nalepi sadržaj.)

### 3. Ubaci token i chat id
U repou: **Settings → Secrets and variables → Actions → New repository secret**, pa dodaj dva:
- `TELEGRAM_TOKEN` = token od BotFather-a
- `TELEGRAM_CHAT_ID` = tvoj chat id

### 4. Pokreni
**Actions** tab → „Oglasna tabla" → **Run workflow**.
Prvi put stiže poruka „✅ Bot za oglasnu tablu je pokrenut". Posle toga stižu samo novi bitni oglasi.

## Svakodnevno

- **Svaka poruka na dnu ima razlog** (npr. `tvoj predmet: Baze podataka 2` ili `događaj/prilika: praks`),
  pa odmah vidiš zašto je stigla.
- **Provera da ništa ne propušta:** u *Settings → Secrets and variables → Actions → Variables*
  dodaj `POSALJI_ODBACENE_TIHO` = `1`. Tada i odbačeni oglasi stižu, ali **bez zvuka** i sa oznakom 🔕.
  Kad se uveriš da radi kako treba, obriši tu promenljivu.
- **Letnji semestar:** kad saznaš asistente, dopiši ih u `config.py` kod predmeta
  (piše se bez kvačica i malim slovima, npr. `"marko markovic"`). Izmenu možeš da uradiš direktno na GitHub-u
  (otvori fajl → ikonica olovke → *Commit changes*).
- **Novi predmet:** dodaj red u `MOJI_PREDMETI` u `config.py`, po uzoru na postojeće.

## Test filtera na starim oglasima (opciono, na računaru)

```
python -X utf8 test_filter.py 01.10.2025
```
Pravi `test_izvestaj.txt` sa listom šta bi stiglo, a šta ne, i zašto.

Ako menjaš `MOJI_PREDMETI`, ponovo napravi listu drugih predmeta:
```
python -X utf8 filter.py
```

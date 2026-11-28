# -*- coding: utf-8 -*-
"""Odlučuje da li je oglas bitan za tebe: odluci(naslov, autor, tekst) -> (bool, razlog)."""
import json
import os
import re
from collections import Counter
from difflib import SequenceMatcher

import config

_CYR = dict(zip(
    "абвгдђежзијклљмнњопрстћуфхцчџш",
    "a b v g d dj e z z i j k l lj m n nj o p r s t c u f h c c dz s".split(),
))
_LAT = str.maketrans("čćžšđ", "cczsd")


def norm(s):
    """Ćirilica -> latinica, mala slova, bez kvačica, '_' -> razmak."""
    s = (s or "").lower()
    s = "".join(_CYR.get(ch, ch) for ch in s)  # radi i za pomešana slova ("Formаlni")
    s = s.replace("đ", "dj").translate(_LAT)
    s = re.sub(r"[_\s]+", " ", s)
    return s.strip()


def _c(pats):
    return [re.compile(p) for p in pats]


def _first(regexes, text):
    return next((r.pattern for r in regexes if r.search(text)), None)


_MOJI = {k: (_c(pats), [norm(a) for a in authors])
         for k, (pats, authors) in config.MOJI_PREDMETI.items()}
_MOJI_NASTAVNICI = {a for _, authors in _MOJI.values() for a in authors}
_DOGADJAJI = _c(config.DOGADJAJI)
_OPSTE = _c(config.OPSTE)
_IZBACI = {k: _c(v) for k, v in config.IZBACI.items()}
_INSTITUT = {norm(a) for a in config.INSTITUT_AUTORI}
_TEKST_DOGADJAJ = _c([r"praks", r"takmic", r"hakaton", r"hackathon", r"kompanij",
                      r"stipendij", r"konkurs", r"radionic", r"gostuj"])


_NIJE_MOJE = {k: _c(v) for k, v in config.NIJE_MOJE.items()}
_JAKO_OPSTE = _c(config.JAKO_OPSTE)
_MOZDA_MOJE = _c(config.MOZDA_MOJE)
_NIJE_NAZIV = _c(config.NIJE_NAZIV)
_NASTAVNE = _c(config.NASTAVNE_RECI)
_IZ_PREDMETA = re.compile(
    r"(kolokvijum\w*|ispit\w*|predispitn\w* obavez\w*|vezb\w*|predavanj\w*|rezultat\w*"
    r"|konsultacij\w*|poen\w*|termin\w*|usmen\w*|pismen\w*)(\s+\w+){0,3}?\s+iz\s+"
    r"(predmeta\s+)?([a-z][\w-]*(\s+[\w-]+){0,4})")


def moj_predmet(title):
    for name, (pats, _) in _MOJI.items():
        if any(p.search(title) for p in pats):
            if any(r.search(title) for r in _NIJE_MOJE.get(name, [])):
                continue
            return name
    return None


def lici_na_predmet(title):
    """'RS - popravni kolokvijum', 'Topologija - predispitne obaveze',
    'Rezultati kolokvijuma iz Geometrije' -> naziv predmeta, inače None."""
    m = _IZ_PREDMETA.search(title)
    if m and not _first(_NIJE_NAZIV, m.group(4)):
        return m.group(4)
    parts = re.split(r"\s[-–]\s|\s-|-\s|:", title, maxsplit=1)
    if len(parts) == 2:
        x, rest = parts[0].strip(" .!"), parts[1]
        if (x and len(x.split()) <= 5 and x not in config.DVOSMISLENI
                and x not in config.GENERICKI_PREFIKSI
                and not _first(_NIJE_NAZIV, x) and _first(_NASTAVNE, rest)):
            return x
    return None


def je_institut(autor):
    return norm(autor) in _INSTITUT


def moj_nastavnik(autor):
    a = norm(autor)
    return any(n in a for n in _MOJI_NASTAVNICI)


def prefix(title):
    return re.split(r"\s[-–]\s|:|,|\(|\s-|-\s", title)[0].strip(" .-!")


# ---------- lista "ostalih predmeta" napravljena iz istorije oglasa ----------
_OSTALI_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "ostali_predmeti.json")


def napravi_listu_ostalih(oglasi):
    cnt = Counter()
    for o in oglasi:
        if je_institut(o["autor"]):
            continue
        p = prefix(norm(o["naslov"]))
        if len(p) >= 3:
            cnt[p] += 1
    moji_nazivi = [norm(k) for k in config.MOJI_PREDMETI]
    out = set(config.OSTALI_DODATNO)
    for p, c in cnt.items():
        if c < 2 or p in config.GENERICKI_PREFIKSI or p in config.NISU_PREDMETI:
            continue
        if moj_predmet(p) or _first(_DOGADJAJI, p) or _first(_OPSTE, p):
            continue
        if any(p in m for m in moji_nazivi) or p in config.DVOSMISLENI:
            continue  # npr. "web programiranje" (bez broja) može biti i tvoj predmet
        out.add(p)
    return sorted(out)


def _stem_regex(name):
    """'paralelno programiranje' -> hvata i 'paralelnog programiranja'."""
    words = name.split()
    parts = [re.escape(w[:max(3, len(w) - 2)]) + r"\w*" if len(w) > 3 else re.escape(w)
             for w in words]
    return re.compile(r"(^|\W)" + r"\s+".join(parts) + r"(\W|$)")


try:
    with open(_OSTALI_FILE, encoding="utf-8") as f:
        _OSTALI = json.load(f)
except FileNotFoundError:
    _OSTALI = list(config.OSTALI_DODATNO)
_OSTALI_STEM = [(n, _stem_regex(n)) for n in _OSTALI if " " in n]
# kratke skraćenice (oop, vlsi, alst...) hvataju se bilo gde u naslovu kao cela reč
_OSTALI_RECI = {n for n in _OSTALI if " " not in n and len(n) >= 3}
_OSTALI_DUGE = [n for n in _OSTALI if len(n) >= 8]


_MOJI_NAZIVI = {norm(k): k for k in config.MOJI_PREDMETI}
_MOJI_NAZIVI.update({norm(a): k for k, al in getattr(config, "MOJI_NAZIVI_DODATNO", {}).items()
                     for a in al})


def moj_predmet_priblizno(title):
    """Greške u kucanju tvojih predmeta: 'baze podatka 2', 'mikroprocesroski sistemi'."""
    p = prefix(title)
    for name, kanon in _MOJI_NAZIVI.items():
        if re.findall(r"\d+", p) != re.findall(r"\d+", name):
            continue
        if abs(len(p) - len(name)) <= 3 and SequenceMatcher(None, p, name).ratio() >= 0.85:
            if any(r.search(title) for r in _NIJE_MOJE.get(kanon, [])):
                continue
            return kanon
    return None


def _bez_broja(s):
    s = re.sub(r"\b(i{1,3}|iv|\d+)\b|\d+", " ", s.replace("web", "veb"))
    return re.sub(r"\s+", " ", s).strip()


def _slicno(a, b, prag=0.88):
    if abs(len(a) - len(b)) > 3:
        return False
    # "web programiranje" vs "veb programiranje 1": razlika je samo u broju -> nije sigurno
    if _bez_broja(a) == _bez_broja(b) or _bez_broja(a) in config.DVOSMISLENI:
        return False
    if moj_predmet(b.replace("1", "2")):  # npr. "baze podataka 1" je blizu tvog BP 2
        return False
    return SequenceMatcher(None, a, b).ratio() >= prag


def tudji_na_pocetku(title):
    """Naslov POČINJE tačnim nazivom drugog predmeta (najsigurniji slučaj)."""
    p = prefix(title)
    words = re.findall(r"[a-z0-9]+", title)
    first = words[0] if words else ""
    for name in _OSTALI:
        if p == name or p.startswith(name + " ") or (" " not in name and first == name):
            return name
    return None


def tudji_predmet(title):
    """Drugi predmet pomenut bilo gde u naslovu, u padežu, kao skraćenica ili sa greškom."""
    p = prefix(title)
    words = re.findall(r"[a-z0-9]+", title)
    for name, rx in _OSTALI_STEM:
        if rx.search(title):
            return name
    for w in words:
        if w in _OSTALI_RECI:
            return w
    # greške u kucanju: "prakitkum iz programiranja 1", "siftverski alati 2", "arhiitektura"
    if len(p) >= 8:
        for name in _OSTALI_DUGE:
            if _slicno(p, name):
                return name
    for w in words:
        if len(w) >= 8:
            for name in _OSTALI_DUGE:
                if " " not in name and _slicno(w, name):
                    return name
    return None


def odluci(naslov, autor="", tekst=""):
    t, b = norm(naslov), norm(tekst)

    m = moj_predmet(t) or moj_predmet_priblizno(t)

    # 1) odbrane radova -> ne stiže (osim odbrane tvoje stručne prakse)
    if _first(_IZBACI["odbrana rada"], t) and m != "Strucna praksa":
        return False, "izbačeno: odbrana rada"

    # 2) tvoj predmet -> stiže
    if m:
        return True, f"tvoj predmet: {m}"

    # 3) samo za Matematiku -> ne stiže
    for kat, regs in _IZBACI.items():
        if kat == "odbrana rada" or (kat == "samo za matematiku" and "informatik" in t):
            continue
        if _first(regs, t):
            return False, f"izbačeno: {kat}"

    # 3) prakse, događaji, stipendije -> stiže
    r = _first(_DOGADJAJI, t)
    if r:
        return True, f"događaj/prilika: {r}"

    # 4) jako opšte (smer, izborni predmeti, "za sve studente"...) -> stiže
    # (smer u zagradi iza naziva drugog predmeta, npr. "Statistika (OAS informatike)", se ne računa)
    t_jako = re.sub(r"\([^)]*\)", " ", t) if tudji_na_pocetku(t) else t
    r = _first(_JAKO_OPSTE, t_jako)
    if r:
        return True, f"opšte: {r}"

    # 5) naslov počinje nazivom drugog predmeta -> ne stiže
    o = tudji_na_pocetku(t)
    if o:
        return False, f"drugi predmet: {o}"

    # 6) naziv bez broja koji može biti tvoj ("Web programiranje - vežbe") -> stiže
    r = _first(_MOZDA_MOJE, t)
    if r:
        return True, "možda tvoj predmet (naziv bez broja)"

    # 7) drugi predmet pomenut usred naslova / skraćenica / greška / oblik naslova
    o = tudji_predmet(t)
    if o:
        return False, f"drugi predmet: {o}"
    o = lici_na_predmet(t)
    if o:
        return False, f"drugi predmet (po obliku naslova): {o}"

    # 5) opšte stvari (rasporedi, rokovi, izborni, VAŽNO...) -> stiže
    r = _first(_OPSTE, t)
    if r:
        return True, f"opšte: {r}"
    if je_institut(autor):
        return True, "opšte obaveštenje instituta"

    # 6) tvoj nastavnik, a ne vidi se predmet -> stiže za svaki slučaj
    if moj_nastavnik(autor):
        return True, "postavio tvoj nastavnik"

    # 7) nastavnik koji ti ne predaje: stiže samo ako tekst liči na praksu/događaj
    r = _first(_TEKST_DOGADJAJ, b)
    if r:
        return True, f"događaj (u tekstu): {r}"
    if autor.strip():
        return False, "nastavnik koji ti ne predaje"
    return True, "nepoznato - šaljem za svaki slučaj"


if __name__ == "__main__":
    # python filter.py  -> pravi ostali_predmeti.json iz oglasi.json
    with open("oglasi.json", encoding="utf-8") as f:
        sve = json.load(f)
    lista = napravi_listu_ostalih([o for o in sve if True])
    with open(_OSTALI_FILE, "w", encoding="utf-8") as f:
        json.dump(lista, f, ensure_ascii=False, indent=0)
    print(len(lista), "naziva drugih predmeta sačuvano u", _OSTALI_FILE)

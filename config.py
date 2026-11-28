# -*- coding: utf-8 -*-
"""TVOJA PODEŠAVANJA - ovo menjaš kad se promene predmeti.

Svi obrasci se proveravaju nad naslovom prebačenim u latinicu, malim slovima,
bez kvačica (č->c, š->s, ž->z, ć->c, đ->dj) i sa '_' zamenjenim razmakom.
Zato pišeš obrasce bez kvačica, npr. 'strucna praksa'.
"""

# Tvoji predmeti: naziv -> (regex obrasci za naslov, nastavnici koji ga drže)
MOJI_PREDMETI = {
    "Kompjuterski vid": (
        [r"kompjutersk\w* vid", r"racunarsk\w* vid", r"computer vision"],
        ["milos pavkovic"],
    ),
    "Internet stvari": (
        [r"internet stvar", r"\biot", r"internet of things"],
        ["aleksandar peulic"],
    ),
    "Kvalitet i testiranje softvera": (
        [r"kvalitet\w* i testiranj", r"testiranj\w* i kvalitet", r"\bkts\b"],
        ["branko arsic", "lazar krstic"],
    ),
    "Strucna praksa": (
        [r"strucn\w* praks"],
        ["ana kaplarevic"],
    ),
    "Baze podataka 2": (
        [r"baze? podataka[ -]?(2|ii)\b", r"\bbp[ -]?(2|ii)\b",
         r"baze? podataka[ -]?(1|i)\s*(i|,|/|&)\s*(2|ii)\b", r"\bbp[ -]?1\s*(i|,|/|&)\s*(bp)?[ -]?2\b"],
        ["ana kaplarevic", "ana vidosavljevic", "marija obrenovic"],
    ),
    "Operativni sistemi 2": (
        [r"operativn\w* sistem\w*[ -]?(2|ii)\b", r"\bos[ -]?(2|ii)\b",
         r"operativn\w* sistem\w*[ -]?(1|i)\s*(i|,|/|&)\s*(2|ii)\b", r"\bos[ -]?1\s*(i|,|/|&)\s*(os)?[ -]?2\b"],
        ["dragutin ostojic"],
    ),
    "Projektni zadatak": (
        [r"projektn\w* zadat"],
        [],
    ),
    "Zavrsni rad": (
        [r"zavrsn\w* rad"],  # odbrane tudjih radova se ipak izbacuju (vidi IZBACI)
        [],
    ),
    "Veb programiranje 2": (
        [r"(web|veb) ?progr?\w*[ -]?(2|ii)\b", r"\b(web|veb)[ -]?(2|ii)\b", r"\b(wp|vp)[ -]?2\b",
         r"(web|veb) ?progr?\w*[ -]?(1|i)\s*(i|,|/|&)\s*(2|ii)\b", r"\b(web|veb|wp)[ -]?1\s*(i|,|/|&)\s*(web|veb|wp)?[ -]?2\b"],
        ["branko arsic", "andreja zivic"],
    ),
    "Mikroprocesorski sistemi": (
        [r"\bmikro ?pr", r"\bmips\b"],
        ["aleksandar peulic", "ljubica mijajilovic"],
    ),
    "Teorija automata i programski prevodioci": (
        [r"\bformaln", r"teorij\w* automat", r"programsk\w* prevodi",
         r"jezick\w* procesor", r"\btapp?\b", r"\bfjaj?p", r"\bfjjp",
         r"teorijsk\w* racunarstv", r"kompajl", r"\bprevodioc"],
        ["tatjana stojanovic", "marija obrenovic", "jelica vasiljevic", "nikola andrijevic"],
    ),
}

# Puni nazivi tvojih predmeta za prepoznavanje grešaka u kucanju (npr. "Baze podatka 2")
MOJI_NAZIVI_DODATNO = {
    "Veb programiranje 2": ["web programiranje 2"],
    "Teorija automata i programski prevodioci": [
        "formalni jezici", "formalni jezici i jezicki procesori"],
    "Operativni sistemi 2": ["operativni sistemi 2"],
    "Baze podataka 2": ["baze podataka 2"],
}

# Ovo se izbacuje čak i kad nije za neki konkretan predmet
IZBACI = {
    # samo odbrane master/završnih/diplomskih/doktorskih radova (ne odbrane projekata i seminarskih)
    "odbrana rada": [
        r"(odbra?n|odbana)\w*.*\b(master|zavrsn|zvrsn|zvarsn|diplomsk|doktorsk|disertacij)",
        r"(master|zavrsn|zvarsn|diplomsk|doktorsk)\w* rad\w*.*(odbra?n|odbana)",
        r"(odbra?n|odbana)\w* (master |zavrsn\w* |diplomsk\w* )?rad(a|ova)\b",
        r"disertacij",
    ],
    "samo za matematiku": [
        r"\b(oas|mas|das)\w* matematik", r"studij\w* matematik", r"studente matematik",
        r"matematik\w* ?- ?(oas|mas)", r"nastavnik\w* matematik", r"\bu skoli\b",
        r"profesor matematike", r"metodik\w* nastave", r"godin\w* matematik",
    ],
}

# JAKO OPŠTE: šalje se čak i ako se u naslovu pominje neki drugi predmet
# (npr. "Konačan spisak izbornih predmeta na OAS Informatike (izmena za predmet X)")
JAKO_OPSTE = [
    r"\bsmer\b", r"\b(oas|mas)\w* informatik", r"(godin\w*|studij\w*) informatik",
    r"izborn\w* predmet", r"spisak izborn", r"prijav\w* za (izborn\w* )?predmet",
    r"^obavestenj\w*\s*-", r"svi studenti|sve studente|za sve student",
]

# Ako naslov sadrži naziv bez broja koji može biti tvoj predmet ("Web programiranje",
# "Baze podataka", "Operativni sistemi"), oglas stiže za svaki slučaj.
MOZDA_MOJE = [
    r"\b(web|veb) ?progr\w*(?![ -]?(1|i)\b)",
    r"\bbaz\w* poda?\w*(?![ -]?(1|i)\b)",
    r"operativn\w* sistem\w*(?![ -]?(1|i)\b)",
]

# DOGAĐAJI i PRILIKE: ovo se šalje uvek (osim odbrana), čak i ako se u naslovu
# pominje neki drugi predmet ili ga je postavio nastavnik koji ti ne predaje.
DOGADJAJI = [
    r"praks", r"\bposao\b", r"pozicij", r"zaposl", r"junior", r"internship",
    r"gostuj", r"takmic", r"hakaton", r"hackathon", r"webinar", r"radionic",
    r"letnj\w* skol", r"seminar\b", r"meetup", r"open day", r"\bkamp\b", r"bootcamp",
    r"challenge", r"quiz", r"kviz", r"olimpijad", r"konferencij", r"karijer",
    r"kompanij", r"stipendij", r"erasmus", r"konkurs", r"mobilnost", r"razmen",
    r"studijsk\w* boravak", r"startap", r"startup",
    r"\b(microsoft|google|jetbrains|huawei|htec|comtrade|endava|nvidia|asseco|ibm|fonis)\b",
    r"predavanj\w* (u okviru|na temu)", r"turnej", r"\bpsmil\b", r"komjuniti", r"community",
]

# OPŠTE: šalje se ako nije prepoznat kao oglas nekog drugog predmeta.
OPSTE = [
    r"izborn", r"modul", r"anket", r"sastan", r"parlament", r"obuk",
    r"raspored", r"ispitn\w* rok", r"apsolvent", r"upis", r"obnov", r"e-?indeks",
    r"vazno", r"nastav\w* u (zimsk|letnj)", r"pocetak nastave", r"zavrsetak nastave",
    r"(oas|mas|studij\w*|studente|godin\w*) informatik", r"\bimi\b", r"predispitn",
    r"popravn\w* kolokvijum\w* za", r"zavrsnih godina",
    r"kalendar", r"radn\w* subot", r"neradn",
    r"(onlajn|online|on-line) nastav", r"nastav\w* na daljinu", r"nastavak\w* nastave",
    r"prijav\w* ispit", r"dodatn\w* popravn",
]

# Kad tvoj predmet ipak NIJE tvoj (npr. stručna praksa u školi je za smer Matematike)
NIJE_MOJE = {
    "Strucna praksa": [r"\bu skoli", r"metodik", r"(mas|oas) matematik", r"\bskolsk"],
}

# Nazivi bez broja koji mogu biti i tvoj predmet; ne smatraju se "drugim predmetom"
DVOSMISLENI = {
    "web programiranje", "veb programiranje", "web", "veb", "baze podataka", "bp",
    "operativni sistemi", "os", "formalni jezici", "strucna praksa", "zavrsni rad",
}

# Prvi deo naslova (pre " - ") sa ovim rečima nije naziv predmeta, nego opšta stvar
NIJE_NAZIV = [
    r"obavest", r"vazno", r"raspored", r"promen", r"izmen", r"termin", r"informacij",
    r"dodatn", r"\bnov", r"\brok", r"semest", r"godin", r"informatik", r"matematik",
    r"studij", r"studen", r"\b(oas|mas|das)\b", r"\bimi\b", r"brucos", r"upis", r"anket",
    r"izborn", r"prijav", r"ispit", r"kolokvij", r"nastav", r"apsolvent", r"covid",
    r"odluk", r"kalendar", r"\btest\b", r"\bproba\b", r"otkaz", r"konsultacij", r"vezb",
    r"predavanj", r"rezultat", r"uvid", r"popravn", r"usmen", r"pismen",
    r"januar", r"februar", r"mart", r"april", r"\bmaj", r"\bjun", r"\bjul", r"avgust",
    r"septemb", r"oktob", r"novemb", r"decemb",
    r"skolsk", r"\bdan\b", r"fakultet", r"organizacij", r"predmet", r"priznavanj",
]

# Drugi deo naslova sa ovim rečima znači da je reč o nastavi nekog predmeta
NASTAVNE_RECI = [
    r"vezb", r"predavanj", r"kolokvij", r"ispit", r"rezultat", r"uvid", r"konsultacij",
    r"predispitn", r"poen", r"ocen", r"termin", r"grup", r"nadoknad", r"nastav",
    r"projekt", r"domac", r"zadat", r"\btest", r"\brok\b", r"rok", r"prijav", r"usmen",
    r"pismen", r"radovi", r"\btim", r"seminarsk", r"tims", r"teams", r"materijal",
    r"predrok", r"otkaz", r"satnic",
]

# Dodatni nazivi/skraćenice drugih predmeta koje automatska lista ne hvata
OSTALI_DODATNO = [
    "vlsi", "arhitektura", "arh", "icr", "ovkp", "si", "la1", "la2", "toi",
    "elektronsko poslovanje", "informacioni sistemi", "teorijske osnove informatike",
    "osnove kritickog misljenja", "projektovanje vlsi", "inovacije u nastavi matematike",
]

# Ovi autori su "institut" (opšta obaveštenja), ne nastavnik nekog predmeta
INSTITUT_AUTORI = ["imi", "institut za matematiku i informatiku", "studentska sluzba"]

# Naslovi koji liče na predmet, a nisu (firme, opšte stvari)
NISU_PREDMETI = {
    "logispin", "lioneight", "startit", "covid", "termini polaganja popravnih kolokvijuma",
}

# Reči koje se ne smatraju nazivom predmeta (za listu "ostalih predmeta")
GENERICKI_PREFIKSI = {
    "vezbe", "predavanja", "predavanje", "rezultati", "obavestenje", "obavestenja",
    "termin", "termini", "ispit", "kolokvijum", "nadoknada", "konsultacije", "vazno",
    "raspored", "napomena", "obavestenje za studente", "info", "informacije",
    "uvid", "upis ocena", "oglas", "nastava", "promena termina", "izmena",
}

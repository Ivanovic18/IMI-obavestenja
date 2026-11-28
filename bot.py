# -*- coding: utf-8 -*-
"""Proverava RSS oglasne table i šalje bitne oglase na Telegram.

Potrebne promenljive okruženja: TELEGRAM_TOKEN, TELEGRAM_CHAT_ID
Stanje (već viđeni oglasi) čuva se u seen.json.
"""
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

import filter as flt

RSS = "https://imi.pmf.kg.ac.rs/rss.php?page=oglasi"
SEEN_FILE = "seen.json"
# True = i odbačeni oglasi stižu, ali bez zvuka (korisno prvih par nedelja za proveru)
POSALJI_ODBACENE_TIHO = os.environ.get("POSALJI_ODBACENE_TIHO", "0") == "1"


def get(url, data=None):
    req = urllib.request.Request(url, data=data, headers={"User-Agent": "oglasi-bot/1.0"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read()


def citaj_rss():
    root = ET.fromstring(get(RSS))
    out = []
    for it in root.iter("item"):
        guid = it.findtext("guid") or it.findtext("link") or ""
        m = re.search(r"id=(\d+)", guid) or re.search(r"/oglasi/(\d+)", it.findtext("link") or "")
        tekst = re.sub(r"<[^>]+>", " ", html.unescape(it.findtext("description") or ""))
        out.append({
            "id": m.group(1) if m else guid,
            "naslov": (it.findtext("title") or "").strip(),
            "autor": (it.findtext("author") or "").strip(),
            "link": (it.findtext("link") or "").strip(),
            "datum": (it.findtext("pubDate") or "").strip(),
            "tekst": re.sub(r"\s+", " ", tekst).strip(),
        })
    return out


def posalji(text, tiho=False):
    token, chat = os.environ["TELEGRAM_TOKEN"], os.environ["TELEGRAM_CHAT_ID"]
    data = urllib.parse.urlencode({
        "chat_id": chat, "text": text, "parse_mode": "HTML",
        "disable_web_page_preview": "true", "disable_notification": "true" if tiho else "false",
    }).encode()
    get(f"https://api.telegram.org/bot{token}/sendMessage", data)


def poruka(o, razlog, odbacen=False):
    e = html.escape
    tekst = o["tekst"][:600] + ("…" if len(o["tekst"]) > 600 else "")
    glava = "🔕 <i>(odbačeno)</i> " if odbacen else "📌 "
    return (f"{glava}<b>{e(o['naslov'])}</b>\n<i>{e(o['autor'])}</i>\n\n{e(tekst)}\n\n"
            f"<a href=\"{e(o['link'])}\">Otvori oglas</a>  ·  <code>{e(razlog)}</code>")


def main():
    oglasi = citaj_rss()
    prvi_put = not os.path.exists(SEEN_FILE)
    seen = set() if prvi_put else set(json.load(open(SEEN_FILE, encoding="utf-8")))

    if prvi_put:
        posalji(f"✅ Bot za oglasnu tablu je pokrenut. Pratim {len(oglasi)} postojećih oglasa, "
                "od sada stižu samo novi i bitni.")
        seen = {o["id"] for o in oglasi}
    else:
        for o in reversed(oglasi):  # od starijeg ka novijem
            if o["id"] in seen:
                continue
            ok, razlog = flt.odluci(o["naslov"], o["autor"], o["tekst"])
            print(("POSLATO " if ok else "ODBACENO ") + o["naslov"] + " | " + razlog)
            if ok:
                posalji(poruka(o, razlog))
            elif POSALJI_ODBACENE_TIHO:
                posalji(poruka(o, razlog, odbacen=True), tiho=True)
            seen.add(o["id"])

    with open(SEEN_FILE, "w", encoding="utf-8") as f:
        json.dump(sorted(seen, key=lambda x: int(x) if str(x).isdigit() else 0)[-2000:], f)


if __name__ == "__main__":
    try:
        main()
    except Exception as ex:
        print("Greška:", ex, file=sys.stderr)
        raise

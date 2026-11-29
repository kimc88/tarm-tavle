#!/usr/bin/env python3
"""Henter benzinpriser (OK Skjern), aktiekurser og nettarif (Tarm Elværk Net, C-kunde)
og skriver data.json. Køres af GitHub Actions hvert kvarter.
Kun Pythons standardbibliotek bruges."""
import json, os, sys, urllib.request, urllib.parse
from datetime import datetime, timezone

OUT = os.path.join(os.path.dirname(__file__), "..", "data.json")
UA = {"User-Agent": "tarm-tavle/1.0 (+github actions)"}


def get(url, headers=None, data=None):
    req = urllib.request.Request(url, headers={**UA, **(headers or {})}, data=data)
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.loads(r.read().decode("utf-8"))


def navn(fuel_type, octane, product):
    t = f"{fuel_type or ''} {product or ''}".lower()
    if "diesel" in t:
        return "Diesel"
    if str(octane or "").startswith("100") or "100" in t:
        return "Oktan 100"
    if str(octane or "").startswith("95") or "95" in t:
        return "Blyfri 95"
    return product or fuel_type or "Ukendt"


def load_old():
    try:
        with open(OUT, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return {}


def benzin():
    items = get("https://mobility-prices.ok.dk/api/v1/fuel-prices")["items"]
    out = []
    for s in items:
        if s.get("postal_code") != 6900:
            continue
        prices = {navn(None, None, p["product_name"]): p["price"] for p in s.get("prices", [])}
        out.append({
            "station": f'OK {s.get("street","")} {s.get("house_number","")}'.strip(),
            "by": s.get("city"),
            "opdateret": s.get("last_updated_time"),
            "priser": prices,
            "kilde": "OK",
        })
    if not out:
        raise RuntimeError("Ingen OK-station i 6900 Skjern fundet")
    return out


AKTIER = [("RILBA.CO", "Ringkjøbing Landbobank"), ("NDA-DK.CO", "Nordea")]
BROWSER = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36"}


def aktier():
    out = []
    for sym, navn in AKTIER:
        j = None
        for host in ("query1", "query2"):
            try:
                j = get(f"https://{host}.finance.yahoo.com/v8/finance/chart/{urllib.parse.quote(sym)}?range=1d&interval=15m", BROWSER)
                break
            except Exception:
                continue
        if j is None:
            raise RuntimeError(f"Kunne ikke hente {sym}")
        r = j["chart"]["result"][0]
        m = r["meta"]
        luk = ((r.get("indicators") or {}).get("quote") or [{}])[0].get("close") or []
        out.append({
            "navn": navn,
            "symbol": sym,
            "kurs": m["regularMarketPrice"],
            "forrige": m.get("chartPreviousClose") or m.get("previousClose"),
            "tid": datetime.fromtimestamp(m["regularMarketTime"], timezone.utc).isoformat(timespec="seconds"),
            "kurve": [round(c, 2) for c in luk if c is not None],
        })
    return out


def tarif():
    flt = json.dumps({"ChargeOwner": ["Tarm Elværk Net A/S"], "ChargeTypeCode": ["TEV-NT-01T"]})
    url = ("https://api.energidataservice.dk/dataset/DatahubPricelist?limit=12&sort=ValidFrom%20desc&filter="
           + urllib.parse.quote(flt))
    recs = get(url)["records"]
    perioder = []
    for r in recs:
        perioder.append({
            "fra": r["ValidFrom"][:10],
            "til": (r.get("ValidTo") or "2099-01-01")[:10],
            "kr": [r[f"Price{i}"] for i in range(1, 25)],
        })
    if not perioder:
        raise RuntimeError("Ingen nettarif fundet")
    return perioder


def main():
    old = load_old()
    new = dict(old)
    fejl = []
    try:
        new["benzin"] = benzin()
    except Exception as e:
        fejl.append(f"OK: {e}")
    try:
        new["aktier"] = aktier()
    except Exception as e:
        fejl.append(f"aktier: {e}")
    try:
        new["nettarif"] = tarif()
    except Exception as e:
        fejl.append(f"nettarif: {e}")
    # Skriv kun hvis indholdet har ændret sig (undgår et commit hvert kvarter)
    if {k: v for k, v in new.items() if k != "hentet"} != {k: v for k, v in old.items() if k != "hentet"}:
        new["hentet"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
        with open(OUT, "w", encoding="utf-8") as f:
            json.dump(new, f, ensure_ascii=False, indent=1)
        print("data.json opdateret")
    else:
        print("Ingen ændringer")
    for f_ in fejl:
        print("ADVARSEL", f_, file=sys.stderr)


if __name__ == "__main__":
    main()

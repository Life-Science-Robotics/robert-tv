"""Lock the ROBERT TV map Excel file into robert-data.locked.json.

Same format as "Lock ROBERT TV data.html": PBKDF2-SHA256 (250,000 rounds) + AES-256-GCM,
so the TV page (index.html) can unlock it with the same password.

It also adds each unit's map position from places.txt (kept next to this script),
so the TV page does not need a list of cities.

Usage:  python lock_data.py "ROBERT TV map data.xlsx" key.txt robert-data.locked.json
Needs:  pip install openpyxl cryptography
"""
import base64, datetime, json, os, re, sys, unicodedata

import openpyxl
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

ITER = 250_000


def iso(v):
    if isinstance(v, datetime.datetime):
        v = v.date()
    if isinstance(v, datetime.date):
        return v.isoformat()
    if v in (None, ""):
        return None
    m = re.match(r"^(\d{1,2})[-./](\d{1,2})[-./](\d{4})", str(v))
    if m:
        return f"{m[3]}-{int(m[2]):02d}-{int(m[1]):02d}"
    m = re.match(r"^\d{4}-\d{2}-\d{2}", str(v))
    return m[0] if m else None


def txt(v):
    s = "" if v is None else str(v).strip()
    return s or None


def read_workbook(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    ws = wb["Units"]
    head = [str(c.value or "").strip().lower() for c in ws[1]]

    def col(*names):
        for n in names:
            for i, h in enumerate(head):
                if h.startswith(n):
                    return i
        return None

    c = dict(serial=col("serial"), customer=col("customer"), city=col("city"), country=col("country"),
             type=col("type", "agreement"), product=col("product"), delivered=col("deliver"))
    units = []
    for r in ws.iter_rows(min_row=2, values_only=True):
        g = lambda k: r[c[k]] if c[k] is not None and c[k] < len(r) else None
        if not txt(g("serial")):
            continue
        units.append({"Serial": txt(g("serial")), "Customer": txt(g("customer")), "City": txt(g("city")),
                      "Country": txt(g("country")), "Type": txt(g("type")), "Product": txt(g("product")),
                      "Delivered": iso(g("delivered"))})
    goals = []
    if "Goals" in wb.sheetnames:
        gs = wb["Goals"]
        gh = [str(x.value or "").strip().lower() for x in gs[1]]
        fi = next((i for i, h in enumerate(gh) if h.startswith("fiscal")), 0)
        si = next((i for i, h in enumerate(gh) if h.startswith("start")), 1)
        ri = next((i for i, h in enumerate(gh) if "robert" in h), 2)
        ai = next((i for i, h in enumerate(gh) if "arus" in h), 3)
        for r in gs.iter_rows(min_row=2, values_only=True):
            if re.search(r"\d{4}\s*/\s*\d{2}", str(r[fi] or "")) and iso(r[si]):
                goals.append({"start": iso(r[si]), "robert": r[ri], "arus": r[ai], "label": True})
    if not units:
        sys.exit("No units found on the Units sheet.")
    return {"units": units, "goals": goals, "birthdays": read_birthdays(wb)}


def read_birthdays(wb):
    """Sheet "Birthdays": Name | Birthday | Show on TV. Only day and month leave this file; never the year."""
    if "Birthdays" not in wb.sheetnames:
        return []
    out = []
    for r in wb["Birthdays"].iter_rows(min_row=2, values_only=True):
        name, bd, show = (list(r) + [None, None, None])[:3]
        if not txt(name) or str(show or "").strip().lower() in ("no", "nej", "n"):
            continue
        if isinstance(bd, (datetime.date, datetime.datetime)):
            day, month = bd.day, bd.month
        else:
            m = re.match(r"^\s*(\d{1,2})[-./ ](\d{1,2})", str(bd or ""))
            if not m:
                continue
            day, month = int(m[1]), int(m[2])
        if 1 <= month <= 12 and 1 <= day <= 31:
            out.append({"name": txt(name), "day": day, "month": month})
    return out


def norm(s):
    s = str(s or "").replace("ø", "o").replace("Ø", "o").replace("æ", "ae").replace("Æ", "ae").replace("å", "aa").replace("Å", "aa").replace("ł", "l").replace("Ł", "l")
    return unicodedata.normalize("NFD", s).encode("ascii", "ignore").decode().lower().strip()


def load_places(path):
    countries, cities = {}, {}
    for line in open(path, encoding="utf-8"):
        p = line.rstrip("\n").split("|")
        if line.startswith("#") and len(p) == 2:
            countries[p[0][1:]] = p[1]
        elif len(p) == 4:
            cities.setdefault((norm(p[0]), p[1]), (float(p[2]), float(p[3])))
    return countries, cities


def add_positions(data, places_file):
    countries, cities = load_places(places_file)
    missing = []
    for u in data["units"]:
        cc = countries.get(norm(u["Country"]))
        u["cc"] = cc
        hit = cities.get((norm(u["City"]), cc)) if cc and u["City"] else None
        if hit:
            u["Latitude"], u["Longitude"] = hit
        elif u["Type"] in ("Sale", "Rental", "Loan", "On order"):
            missing.append(f'{u["Serial"]} ({u["City"] or "no city"}, {u["Country"] or "no country"})')
    return missing


def lock(payload, password):
    salt, iv = os.urandom(16), os.urandom(12)
    key = PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt, iterations=ITER).derive(password.encode("utf-8"))
    ct = AESGCM(key).encrypt(iv, json.dumps(payload, ensure_ascii=False).encode("utf-8"), None)
    b = lambda x: base64.b64encode(x).decode("ascii")
    return json.dumps({"v": 1, "iter": ITER, "salt": b(salt), "iv": b(iv), "ct": b(ct)})


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    xlsx, keyfile, out = sys.argv[1:]
    password = open(keyfile, encoding="utf-8-sig").read().strip()
    if len(password) < 12:
        sys.exit("The password in the key file must be at least 12 characters.")
    data = read_workbook(xlsx)
    missing = add_positions(data, os.path.join(os.path.dirname(os.path.abspath(__file__)), "places.txt"))
    data["locked"] = datetime.date.today().isoformat()
    open(out, "w", encoding="ascii").write(lock(data, password))
    on_map = [u for u in data["units"] if u["Type"] in ("Sale", "Rental", "Loan")]
    print(f"Locked {len(data['units'])} units ({len(on_map)} on the map) and {len(data['birthdays'])} birthdays into {out}")
    if missing:
        print("Not on the map (city not found - fix the spelling or add a line to places.txt):")
        for m in missing:
            print("  " + m)

"""Compare the inventory list with the ROBERT TV map Excel file and print what changed, as JSON.

Usage: python find_changes.py "Life Science Robotics ApS Inventory List.xlsx" "ROBERT TV map data.xlsx"

Reports:
  new        serials in the inventory list (ROB and RAU sheets) that are not on the TV sheet yet
  delivered  units the TV sheet has as "On order" that the inventory now shows at a customer
  changed    units whose inventory status differs from the TV sheet. Report only: the TV sheet wins.
Inventory status codes: C = at customer, D = demo/rent, A/AT = in house, Q = quarantine, P = in production, R = receiving.
"""
import datetime, json, sys
import openpyxl

TYPE_FROM_STATUS = {"C": "Sale", "D": "Rental", "A": "In stock", "AT": "In stock", "Q": "In stock", "P": "On order", "R": "On order"}


def d(v):
    return v.date().isoformat() if isinstance(v, datetime.datetime) else None


def inventory(path):
    wb = openpyxl.load_workbook(path, data_only=True)
    out = {}
    for sheet, product in (("ROB Inventory list", "ROBERT"), ("RAU Inventory list", "ARUS")):
        if sheet not in wb.sheetnames:
            continue
        cur = None
        for r in wb[sheet].iter_rows(min_row=5, max_col=8, values_only=True):
            sn = str(r[0]).strip() if r[0] is not None else ""
            if sn and not sn.lower().startswith("serial"):
                cur = sn
                out[cur] = {"serial": cur, "product": product, "periods": []}
            if cur and (r[2] or r[6]):
                out[cur]["periods"].append({"customer": " ".join(str(r[2]).split()) if r[2] else None,
                                            "start": d(r[4]), "status": str(r[6]).strip() if r[6] else None})
    for u in out.values():
        ps = u["periods"]
        cust = next((p["customer"] for p in reversed(ps) if p["customer"]), None)
        status = next((p["status"] for p in reversed(ps) if p["status"]), None)
        first = next((p["start"] for p in ps if p["customer"] == cust and p["start"]), None)
        u.update(customer=cust, status=status, type=TYPE_FROM_STATUS.get(status), since=first)
        del u["periods"]
    return out


def tv(path):
    ws = openpyxl.load_workbook(path, data_only=True)["Units"]
    head = [str(c.value or "").strip().lower() for c in ws[1]]
    rows = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        row = dict(zip(head, r))
        if row.get("serial"):
            rows[str(row["serial"]).strip()] = row
    return rows


if __name__ == "__main__":
    inv, cur = inventory(sys.argv[1]), tv(sys.argv[2])
    new = [u for s, u in inv.items() if s not in cur]
    delivered, changed = [], []
    for s, u in inv.items():
        if s not in cur:
            continue
        t = str(cur[s].get("type") or cur[s].get("agreement") or "")
        if t in ("On order", "") and u["type"] in ("Sale", "Rental"):
            delivered.append(u)
        elif u["type"] and t and u["type"] != t and not (t == "Loan" and u["type"] == "Rental"):
            changed.append({**u, "tv_type": t, "tv_customer": cur[s].get("customer")})
    print(json.dumps({"new": new, "delivered": delivered, "changed": changed}, ensure_ascii=False, indent=1))

#!/usr/bin/env python3
"""Genera i CSV di Northwind con le date spostate fino a oggi.

Origine: instnwnd.sql ufficiale Microsoft (sql-server-samples).
Le colonne data di Orders (OrderDate, RequiredDate, ShippedDate) vengono
spostate di un numero INTERO DI SETTIMANE, cosi' il giorno della settimana
resta quello originale e nessun ordine ne' spedizione cade nel futuro (le sole date future sono le RequiredDate).
Le altre date (BirthDate, HireDate dei dipendenti) NON vengono spostate.

Uso:  python scripts/build_northwind_csv.py [--out data] [--today AAAA-MM-GG]
"""
import argparse, csv, datetime as dt, os, re, sqlite3, urllib.request

URL = ("https://raw.githubusercontent.com/microsoft/sql-server-samples/master/"
       "samples/databases/northwind-pubs/instnwnd.sql")
SKIP_COLS = {"Photo", "PhotoPath", "Picture"}      # binari: non servono
DATE_COLS = ("OrderDate", "RequiredDate", "ShippedDate")

def load_sql(path):
    if path and os.path.exists(path):
        return open(path, encoding="utf-8").read()
    return urllib.request.urlopen(URL).read().decode("utf-8")

def build_db(t):
    sch = {}
    for m in re.finditer(r'CREATE TABLE "([A-Za-z ]+)" \((.*?)\n\)', t, re.S):
        cols = re.findall(r'^\s+"(\w+)"\s+(?:"?\w+"?)', m.group(2), re.M)
        sch[m.group(1)] = [c for c in cols if not c.startswith(("PK_", "FK_", "CK_", "DF_"))]
    db = sqlite3.connect(":memory:")
    for k, v in sch.items():
        db.execute('create table "%s" (%s)' % (k, ",".join('"%s"' % c for c in v)))
    for p in re.split(r"(?m)^(?=INSERT )", t):
        if not p.startswith("INSERT"):
            continue
        p = re.split(r"(?mi)^\s*go\s*$", p)[0].strip()
        p = p.replace("INSERT INTO ", "INSERT ").replace('INSERT "', 'INSERT INTO "', 1)
        p = re.sub(r"\bN'", "'", p)
        p = re.sub(r"\b0x[0-9A-Fa-f]+", "NULL", p)
        db.execute(p)
    return db, sch

def pdate(s):
    if s is None: return None
    m, d, y = map(int, s.split("/"))
    return dt.date(y, m, d)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="data")
    ap.add_argument("--sql", default="instnwnd.sql")
    ap.add_argument("--today", default=None)
    a = ap.parse_args()
    today = dt.date.fromisoformat(a.today) if a.today else dt.date.today()
    db, sch = build_db(load_sql(a.sql))

    # ancora: ultimo OrderDate/ShippedDate (RequiredDate e' una scadenza futura per natura)
    cur = db.execute('select OrderDate, ShippedDate from Orders')
    last = max(pdate(x) for r in cur for x in r if x)
    weeks = (today - last).days // 7          # arrotonda per difetto
    delta = dt.timedelta(weeks=weeks)
    os.makedirs(a.out, exist_ok=True)

    for tab, cols in sch.items():
        keep = [c for c in cols if c not in SKIP_COLS]
        rows = db.execute('select %s from "%s"' % (",".join('"%s"' % c for c in keep), tab)).fetchall()
        fn = os.path.join(a.out, tab.replace(" ", "") + ".csv")
        with open(fn, "w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(keep)
            for r in rows:
                r = list(r)
                for i, c in enumerate(keep):
                    if tab == "Orders" and c in DATE_COLS and r[i]:
                        r[i] = (pdate(r[i]) + delta).isoformat()
                    elif r[i] is None:
                        r[i] = ""
                w.writerow(r)
        print(fn, len(rows))
    print("Ultimo evento originale:", last, "-> spostamento:", weeks, "settimane; oggi:", today)

if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""Alat admin kunci Pengurus Kampung. Hanya perpustakaan standard Python 3.
Persediaan (sekali):  set PK_ADMIN_TOKEN=<token admin>   (Windows: setx; Linux/Mac: export)
Pilihan:              PK_BASE_URL=https://pengurus-kampung-full-game.netlify.app

  python pk_admin.py gen jualan.csv kunci.csv     jana kunci untuk baris yang belum ada kunci
  python pk_admin.py list                         senarai semua rekod (tanpa kunci biasa)
  python pk_admin.py info   <KUNCI atau ID>
  python pk_admin.py revoke <KUNCI atau ID>       matikan (berkuat kuasa selepas semakan seterusnya)
  python pk_admin.py unrevoke <KUNCI atau ID>
  python pk_admin.py reset  <KUNCI atau ID>       kosongkan senarai peranti (pembeli tukar telefon)

CSV masuk: tiga lajur: Nama, Telefon, WhatsApp Nickname (nama lajur lain yang diterima: name; phone, telefon number, nombor telefon; nickname, nama whatsapp).
Salam dalam mesej guna WhatsApp Nickname kalau ada, kalau kosong guna Nama. Simpan daripada Google Sheet atau Excel sebagai CSV.
Lajur 'Kunci' dan 'Pautan WA' ditambah. Baris yang sudah ada Kunci dilangkau, jadi selamat dijalankan berulang.
Mesej: edit mesej.txt di sebelah skrip ({nama} {kunci} {url} diganti). Tiada kunci disimpan dalam fail selain CSV keluaran, jaga fail itu."""
import csv, json, os, sys, urllib.error, urllib.parse, urllib.request
from pathlib import Path

BASE = os.environ.get("PK_BASE_URL", "https://pengurus-kampung-full-game.netlify.app").rstrip("/")
DEFAULT_MSG = ("Salam {nama}, terima kasih beli Pengurus Kampung! Ini kunci kau: {kunci}\n\n"
               "1) Buka {url}\n2) Baca README dulu (penting)\n3) Pasang sebagai ikon dan masukkan kunci\n\n"
               "Simpan kunci ini di tempat selamat untuk rujukan masa depan. Kunci boleh guna pada 3 peranti.")

def call(action, **kw):
    tok = os.environ.get("PK_ADMIN_TOKEN")
    if not tok: sys.exit("Set PK_ADMIN_TOKEN dulu.")
    req = urllib.request.Request(BASE + "/api/admin", data=json.dumps({"action": action, **kw}).encode(),
        headers={"Authorization": "Bearer " + tok, "Content-Type": "application/json"}, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=30) as r: return json.load(r)
    except urllib.error.HTTPError as e:
        try: msg = json.load(e).get("error")
        except Exception: msg = e.reason
        sys.exit(f"Ralat {e.code}: {msg}")

def phone(p):
    d = "".join(c for c in str(p) if c.isdigit())
    return "60" + d[1:] if d.startswith("0") else d

def pick(row, names):
    for k in row:
        if k and k.strip().lower() in names: return k
    return None

def gen(src, dst):
    with open(src, newline="", encoding="utf-8-sig") as f: rows = list(csv.DictReader(f))
    if not rows: sys.exit("CSV kosong.")
    kn, kp = pick(rows[0], {"nama", "name"}), pick(rows[0], {"telefon", "phone", "telefon number", "phone number", "nombor telefon", "whatsapp", "no", "no telefon", "no. telefon"})
    kw = pick(rows[0], {"whatsapp nickname", "nickname", "nama whatsapp", "wa nickname", "whatsapp nick"})
    if not kn: sys.exit("Tiada lajur Nama.")
    ck = pick(rows[0], {"kunci"}) or "Kunci"
    todo = [r for r in rows if not (r.get(ck) or "").strip()]
    msg = (Path(__file__).with_name("mesej.txt").read_text(encoding="utf-8") if Path(__file__).with_name("mesej.txt").exists() else DEFAULT_MSG)
    if todo:
        # label = nama sahaja pada server tidak digalakkan; guna nombor baris supaya tiada data peribadi di server
        res = call("gen", count=len(todo), labels=[f"baris-{rows.index(r) + 2}" for r in todo])
        for r, k in zip(todo, res["keys"]): r[ck] = k["key"]
    for r in rows:
        k = (r.get(ck) or "").strip()
        text = msg.format(nama=((r.get(kw) or "").strip() if kw else "") or r[kn].strip(), kunci=k, url=BASE + "/")
        ph = phone(r[kp]) if kp and r.get(kp) else ""
        r["Pautan WA"] = f"https://wa.me/{ph}?text={urllib.parse.quote(text)}" if ph else ""
    cols = list(rows[0].keys()); cols += [c for c in ("Kunci", "Pautan WA") if c not in cols]
    with open(dst, "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, fieldnames=cols); w.writeheader(); w.writerows(rows)
    print(f"{len(todo)} kunci baru dijana, {len(rows) - len(todo)} dilangkau. Ditulis ke {dst}")

def target(a):
    return {"key": a} if a.upper().startswith("PK-") or len(a) >= 20 and "-" not in a else {"id": a}

def main(a):
    if not a or a[0] in ("-h", "--help"): print(__doc__); return
    c = a[0]
    if c == "gen" and len(a) == 3: gen(a[1], a[2])
    elif c == "list":
        r = call("list"); print(f"{r['count']} rekod")
        for x in r["records"]: print(x["id"], x["src"], x["status"], f"{len(x['devices'])} peranti", x["label"] or "")
    elif c in ("info", "revoke", "unrevoke", "reset") and len(a) == 2:
        print(json.dumps(call(c, **target(a[1])), indent=1, ensure_ascii=False))
    else: print(__doc__)

if __name__ == "__main__": main(sys.argv[1:])

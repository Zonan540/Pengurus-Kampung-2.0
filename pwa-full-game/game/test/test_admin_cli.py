import csv, importlib.util, json, sys, tempfile, os
from pathlib import Path
R = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("pk_admin", R / "tools/pk_admin.py"); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
calls = []
def fake(action, **kw):
    calls.append((action, kw))
    if action == "gen": return {"keys": [{"key": f"PK-AAAA-BBBB-CCCC-DD{i:02d}", "id": "x"} for i in range(kw["count"])]}
    return {}
m.call = fake
d = tempfile.mkdtemp(); src, dst = d + "/in.csv", d + "/out.csv"
open(src, "w", encoding="utf-8").write("Tarikh,Nama,Telefon,WhatsApp Nickname,Kunci\n1/1,Ali bin Abu,0123456789,Bro Ali,\n2/1,Siti Aminah,+60 19-876 5432,,PK-OLD1-OLD1-OLD1-OLD1\n3/1,Ah Chong,,,\n")
m.gen(src, dst)
rows = list(csv.DictReader(open(dst, encoding="utf-8-sig")))
assert calls[0][1]["count"] == 2 and calls[0][1]["labels"] == ["baris-2", "baris-4"], calls
assert rows[0]["Kunci"].startswith("PK-AAAA") and rows[1]["Kunci"] == "PK-OLD1-OLD1-OLD1-OLD1" and rows[2]["Kunci"].startswith("PK-AAAA")
assert rows[0]["Pautan WA"].startswith("https://wa.me/60123456789?text=") and "PK-AAAA" in rows[0]["Pautan WA"].replace("%2D", "-")
assert rows[1]["Pautan WA"].startswith("https://wa.me/60198765432?text=") and rows[2]["Pautan WA"] == ""
u=__import__("urllib.parse").parse.unquote
assert "Salam Bro Ali," in u(rows[0]["Pautan WA"]) and "Ali bin Abu" not in u(rows[0]["Pautan WA"])
assert "Salam Siti Aminah," in u(rows[1]["Pautan WA"])
m.gen(dst, d + "/out2.csv"); assert len(calls) == 1, "jalan semula tak jana kunci baru"
assert m.target("PK-ABCD-EFGH-JKLM-NPQR") == {"key": "PK-ABCD-EFGH-JKLM-NPQR"} and m.target("abcdef123456") == {"id": "abcdef123456"}
print("CLI lulus")

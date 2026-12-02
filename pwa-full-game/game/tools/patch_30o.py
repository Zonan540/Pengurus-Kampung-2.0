#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 7: 60 kelab baharu yang diluluskan Zonan (2 Dis 2026, draf claude/draf-60-kelab-baharu-2dis.md).
20 Super (tanpa gelaran), 20 Daerah, 20 Amatur. Nama, negeri, stadium dan kit tetap. Dunia lama tak berubah."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

# (nama, negeri, wilayah/dist, stadium, warna A, warna B)  -- warna = indeks PALETTE
SUPER = [
 ("Jengking FC","Johor","Lembah Tebrau","Stadium Selat Tebrau",11,13),
 ("Rejang Athletic","Sarawak","Lembah Rejang","Stadium Lembah Rejang",6,5),
 ("Gergasi Merah FC","Selangor","Lembah Klang","Stadium Gergasi Raya",1,3),
 ("Kota Langit FC","Kuala Lumpur","Kota Langit","Stadium Menara Langit",12,10),
 ("Penyu FC","Terengganu","Pantai Timur","Stadium Pantai Timur",6,3),
 ("Bintang Utara FC","Kedah","Lembah Muda","Stadium Bintang Utara",4,10),
 ("Buffalo Souljah United","Negeri Sembilan","Lembah Linggi","Stadium Minang Raya",8,3),
 ("Pulau Mutiara FC","Pulau Pinang","Selat Mutiara","Stadium Selat Mutiara",7,13),
 ("Kinabalu Rimba FC","Sabah","Pantai Barat","Stadium Rimba Kinabalu",16,11),
 ("Borneo Di Raja Rovers","Brunei","Bandar Mahkota","Stadium Mahkota Diraja",3,11),
 ("Kota Pelanduk FC","Melaka","Kota Lama","Stadium Kota Pelanduk",19,13),
 ("Wau Merah United","Kelantan","Rantau Wau","Stadium Rantau Wau",1,10),
 ("Chuping Rimau FC","Perlis","Padang Chuping","Stadium Ladang Chuping",15,2),
 ("Gaur Emas FC","Perak","Lembah Kinta","Stadium Gaur Emas",9,13),
 ("Gajah Titiwangsa FC","Pahang","Lembah Pahang","Stadium Gajah Raya",5,6),
 ("Labah-Labah Jaya FC","Selangor","Bandar Jaya Utara","Stadium Labah Jaya",0,10),
 ("Kumbang Cempaka FC","Negeri Sembilan","Lembah Rembau","Stadium Cempaka Raya",3,17),
 ("Arus Timur FC","Kelantan","Lembah Galas","Stadium Arus Timur",3,0),
 ("Tanah Subur United","Pahang","Tanah Rancangan Jengka","Stadium Tanah Subur",2,3),
 ("Anggerik Perkasa FC","Selangor","Seksyen Anggerik","Stadium Anggerik Raya",14,10),
]
DAERAH = [
 ("Taiping United","Perak","Taiping",2,10),("Sungai Petani City","Kedah","Sungai Petani",1,15),
 ("Teluk Intan Athletic","Perak","Teluk Intan",3,6),("Bukit Mertajam FC","Pulau Pinang","Bukit Mertajam",0,3),
 ("Butterworth Perkasa","Pulau Pinang","Butterworth",5,11),("Nilai United","Negeri Sembilan","Nilai",4,13),
 ("Kajang City","Selangor","Kajang",1,6),("Rawang Athletic","Selangor","Rawang",7,10),
 ("Pasir Gudang FC","Johor","Pasir Gudang",11,5),("Skudai Perkasa","Johor","Skudai",9,3),
 ("Batu Gajah FC","Perak","Batu Gajah",8,10),("Tanah Rata United","Pahang","Tanah Rata",2,15),
 ("Jitra City","Kedah","Jitra",12,11),("Kota Marudu FC","Sabah","Kota Marudu",16,6),
 ("Tambunan Athletic","Sabah","Tambunan",18,10),("Saratok United","Sarawak","Saratok",5,15),
 ("Bau Perkasa","Sarawak","Bau",17,10),("Jeli FC","Kelantan","Jeli",1,13),
 ("Jerteh City","Terengganu","Jerteh",0,10),("Ayer Keroh Athletic","Melaka","Ayer Keroh",19,3),
]
AMATUR = [
 ("Sungai Siput FC","Perak","Sungai Siput",2,6),("Bagan Serai Rangers","Perak","Bagan Serai",1,10),
 ("Gurun Rovers","Kedah","Gurun",0,13),("Sik Muda","Kedah","Sik",3,9),
 ("Kuala Kubu Bharu FC","Selangor","Kuala Kubu Bharu",11,10),("Tanjung Karang Rangers","Selangor","Tanjung Karang",5,6),
 ("Bahau Athletic","Negeri Sembilan","Bahau",8,3),("Pedas Rovers","Negeri Sembilan","Pedas",4,10),
 ("Yong Peng FC","Johor","Yong Peng",7,11),("Parit Raja Muda","Johor","Parit Raja",14,10),
 ("Chukai Rangers","Terengganu","Chukai",6,3),("Ajil Rovers","Terengganu","Ajil",2,10),
 ("Mentakab Athletic","Pahang","Mentakab",1,6),("Dabong FC","Kelantan","Dabong",3,1),
 ("Ketereh Muda","Kelantan","Ketereh",0,10),("Telupid Rangers","Sabah","Telupid",16,10),
 ("Lundu Rovers","Sarawak","Lundu",19,5),("Kanowit Athletic","Sarawak","Kanowit",9,13),
 ("Balik Pulau FC","Pulau Pinang","Balik Pulau",12,6),("Merlimau Rangers","Melaka","Merlimau",15,1),
]
assert len(SUPER)==len(DAERAH)==len(AMATUR)==20
import json
def js(s): return json.dumps(s, ensure_ascii=False)
def rows(L, st):
    o=[]
    for r in L:
        if len(r)==6: n,s,d,stad,a,b=r; extra=",nk:''"
        else:
            n,s,d,a,b=r; stad=("Stadium Majlis Perbandaran "+d) if st=='D' else "Padang "+d; extra=""
        o.append("{d:%s,s:%s,n:%s,st:%s,k:[PALETTE[%d],PALETTE[%d]]%s}"%(js(d),js(s),js(n),js(stad),a,b,extra))
    return "["+",\n  ".join(o)+"]"
block = "const NEWCLUBS6={1:%s,\n 4:%s,\n 6:%s};\n" % (rows(SUPER,'S'), rows(DAERAH,'D'), rows(AMATUR,'A'))
sub1("function newClubDefs6(spare){", block + "function newClubDefs6(spare){")
# gelaran tetap (kosong untuk Super)
sub1("if(x.mgr)c.mgr=x.mgr}", "if(x.mgr)c.mgr=x.mgr;if(x.nk!==undefined)c.nick=x.nk}")
# paparan kad pemilih tanpa gelaran
sub1("<div class=\"k\">${esc(c.nick)} · ${esc(c.dist)}, ${esc(c.state)}</div>", "<div class=\"k\">${c.nick?esc(c.nick)+' · ':''}${esc(c.dist)}, ${esc(c.state)}</div>")
P.write_text(t, encoding="utf-8")

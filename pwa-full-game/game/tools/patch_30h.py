#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 3: Piala FA 120 kelab (selepas patch_30g).
Dunia baharu (S.w6): R1 tahap 3-6 (80 kelab, semua main -> 40), R2 +Kebangsaan (60 -> 32, 4 bye), R3 +Super (52 -> 32, 12 bye), R32 32 kelab.
Dunia lama tidak berubah. Piala TBPM dan Asia guna S.lg[1]/S.lg[2] jadi terus betul."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

sub1("""  let alive,nb=0;
  if(round==='R1'){alive=S.lg[3].slice();nb=4}""",
"""  let alive,nb=0;
  if(S.w6&&FA_T6[round]){const e=FA_T6[round];alive=[...(prev?[...win(prev),...pb(prev)]:[]),...e.add.flatMap(l=>S.lg[l])];nb=Math.max(0,2*e.t-alive.length)}
  else if(round==='R1'){alive=S.lg[3].slice();nb=4}""")
sub1("function drawFA2(round){", "const FA_T6={R1:{add:[6,5,4,3],t:40},R2:{add:[2],t:32},R3:{add:[1],t:32}};\nfunction drawFA2(round){")
sub1("""  const rd=t===2?'R2':t===1?'R32':null;if(rd)""",
"""  const rd=S.w6?(t===2?'R2':t===1?'R3':null):(t===2?'R2':t===1?'R32':null);if(rd)""")
sub1("${S.faV===2?'60 kelab: Liga Kampung bermula di Pusingan 1,",
     "${S.w6&&S.faV===2?'120 kelab: Liga Amatur hingga Liga Negeri bermula di Pusingan 1, Liga Kebangsaan masuk di Pusingan 2, Liga Super masuk di Pusingan 3. Kelab terkuat dapat bye di pusingan masuk. Kalah satu perlawanan, keluar. Undian rawak selepas setiap pusingan. Kelab divisyen lebih rendah menjadi tuan rumah.':S.faV===2?'60 kelab: Liga Kampung bermula di Pusingan 1,")
sub1("  else if(round==='R32')alive=[...win('R3'),...S.lg[1]];","  else if(round==='R32')alive=S.w6?[...win('R3'),...pb('R3')]:[...win('R3'),...S.lg[1]];")
P.write_text(t, encoding="utf-8"); print("ok")

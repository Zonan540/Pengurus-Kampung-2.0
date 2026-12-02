#!/usr/bin/env python3
"""3.0 dunia 120 kelab, langkah 4b: endgame Anak Tempatan dunia baharu = bertahan 2 musim berturut-turut di Liga Super
dengan skuad 100% tempatan (selepas patch_30k). Dunia lama kekal juara Liga Kebangsaan."""
from pathlib import Path
P = Path(__file__).resolve().parent.parent / "src/index.src.html"
t = P.read_text(encoding="utf-8")
def sub1(old, new):
    global t
    assert t.count(old) == 1, (t.count(old), old[:90]); t = t.replace(old, new)

sub1("const LOC_MIN=3;", "const LOC_MIN=3,LOC_SUP=2;\nfunction locGoal(){return WORLD===6?`bertahan ${LOC_SUP} musim berturut-turut di ${LG_NAME[1]} dengan skuad 100% tempatan`:'menjuarai Liga Kebangsaan dengan skuad 100% tempatan'}")
sub1("function locSeasonEnd(rec){const C=S.chal;", """function locSeasonEnd6(rec){const C=S.chal;if(!C||C.st!=='on'||!S.user||S.user!==C.cid||!rec.user)return;const l=rec.user.l,pos=rec.user.pos,no=chalNo();
  if(l!==1){C.sup=0;if(pos===1)inbox('league',`Anak Tempatan: juara ${LG_NAME[l]||'divisyen'}`,`${C.nm} juara ${LG_NAME[l]||'divisyen'} dengan skuad tempatan. Cabaran belum tamat: naik ke ${LG_NAME[1]} dan bertahan ${LOC_SUP} musim berturut-turut.`,{read:true});return}
  if(pos>escSafe()){C.sup=0;inbox('league','Anak Tempatan: turun taraf',`${C.nm} tamat di kedudukan ${pos} dan turun dari ${LG_NAME[1]}. Kiraan musim bertahan dimulakan semula. Cabaran belum tamat: naik semula dan bertahan ${LOC_SUP} musim berturut-turut.`,{read:true});return}
  const[n,tt]=locSquad();if(n!==tt){C.sup=0;inbox('league','Anak Tempatan: skuad tak 100% tempatan',`${C.nm} selamat di ${LG_NAME[1]} tetapi skuad belum 100% anak ${C.state} (${n} / ${tt}), jadi musim ini tak dikira.`,{read:true});return}
  C.sup=(C.sup||0)+1;
  if(C.sup>=LOC_SUP){chalEnd('won','',{n,t:tt,sup:C.sup});C.ask=1;(S.trophies=S.trophies||[]).push({s:S.season,c:C.cid,t:'Cabaran Anak Tempatan berjaya'});
    inbox('award','Cabaran Anak Tempatan berjaya',`${C.nm} bertahan ${LOC_SUP} musim berturut-turut di ${LG_NAME[1]} dengan skuad 100% anak ${C.state}, pada musim ke-${no}. Kad kongsi cabaran ada di halaman Utama.`);
    achGive('chalnegeri',`${C.nm}, ${C.state}, musim ke-${no}.`);return}
  inbox('league',`Anak Tempatan: musim ${C.sup} daripada ${LOC_SUP} di ${LG_NAME[1]}`,`${C.nm} selamat di ${LG_NAME[1]} dengan skuad 100% anak ${C.state}. Bertahan ${LOC_SUP-C.sup} musim lagi untuk menamatkan cabaran.`,{read:true})}
function locSeasonEnd(rec){if(WORLD===6)return locSeasonEnd6(rec);const C=S.chal;""")
sub1("goal=esc_?'kelab selamat daripada penyingkiran':loc?'menjuarai Liga Kebangsaan dengan skuad 100% tempatan':", "goal=esc_?'kelab selamat daripada penyingkiran':loc?locGoal():")
sub1("`Menangi Liga Kebangsaan bersama ${c.name} dengan skuad 100% anak ${c.state}. ${n} pemain",
     "`${WORLD===6?`Naik ke ${LG_NAME[1]} dan bertahan ${LOC_SUP} musim berturut-turut`:'Menangi Liga Kebangsaan'} bersama ${c.name} dengan skuad 100% anak ${c.state}. ${n} pemain")
sub1("chalEnd('lost','Sekatan dilepaskan sebelum menjuarai Liga Kebangsaan dengan skuad 100% tempatan.',{rel:1});",
     "chalEnd('lost','Sekatan dilepaskan sebelum '+locGoal()+'.',{rel:1});")
sub1("<span class=\"lbl\">Divisyen kini</span><b>${LG_SHORT[c?c.tier:3]||'—'}</b></div></div>\n    <p class=\"mute\" style=\"font-size:.88rem\">Hanya warganegara",
     "<span class=\"lbl\">Divisyen kini</span><b>${LG_SHORT[c?c.tier:3]||'—'}</b></div>${WORLD===6?`<div class=\"tile\"><span class=\"lbl\">Musim di ${esc(LG_NAME[1])}</span><b>${C.sup||0} / ${LOC_SUP}</b></div>`:''}</div>\n    <p class=\"mute\" style=\"font-size:.88rem\">Hanya warganegara")
sub1("pelapis akademi. Menangi Liga Kebangsaan dengan skuad 100% tempatan. Tiada had masa.", "pelapis akademi. ${WORLD===6?`Bertahan ${LOC_SUP} musim berturut-turut di ${LG_NAME[1]} dengan skuad 100% tempatan.`:'Menangi Liga Kebangsaan dengan skuad 100% tempatan.'} Tiada had masa.")
sub1("${won?`${esc(C.nm)} juara Liga Kebangsaan dengan skuad 100% anak ${esc(C.state)} pada musim ke-${C.end.no} (${seasonLabel(C.end.s)}).`",
     "${won?`${esc(C.nm)} ${WORLD===6?`bertahan ${LOC_SUP} musim berturut-turut di ${esc(LG_NAME[1])}`:'juara Liga Kebangsaan'} dengan skuad 100% anak ${esc(C.state)} pada musim ke-${C.end.no} (${seasonLabel(C.end.s)}).`")
sub1("(won?`Juara Liga Kebangsaan, skuad 100% anak ${C.state}`:`Sasaran tidak dicapai`)", "(won?(WORLD===6?`Bertahan ${LOC_SUP} musim di ${LG_NAME[1]}, skuad 100% anak ${C.state}`:`Juara Liga Kebangsaan, skuad 100% anak ${C.state}`):`Sasaran tidak dicapai`)")
sub1("[won?'YA':'TIDAK','Juara Liga Kebangsaan']", "[won?'YA':'TIDAK',WORLD===6?`Bertahan di ${LG_NAME[1]}`:'Juara Liga Kebangsaan']")
sub1("UI.chal==='local'?'Menangi Liga Kebangsaan dengan skuad 100% pemain kelahiran negeri kelab kau. Pada hari pertama,",
     "UI.chal==='local'?(WORLD===6?'Naik ke '+LG_NAME[1]+' dan bertahan '+LOC_SUP+' musim berturut-turut dengan skuad 100% pemain kelahiran negeri kelab kau. Kalau turun taraf, kiraan bermula semula. ':'Menangi Liga Kebangsaan dengan skuad 100% pemain kelahiran negeri kelab kau. ')+'Pada hari pertama,")
sub1("Kelab negeri lain dikunci. Tiada had masa. Kau boleh lepaskan sekatan bila-bila masa, tetapi keputusan itu tidak boleh diundur dan tiada lencana.':UI.chal==='asia'",
     "Kelab negeri lain dikunci. Tiada had masa. Kau boleh lepaskan sekatan bila-bila masa, tetapi keputusan itu tidak boleh diundur dan tiada lencana.':UI.chal==='asia'")
sub1("d:'Menjuarai Liga Kebangsaan dengan skuad 100% pemain kelahiran negeri kelab.'}", "d:'Menamatkan cabaran Anak Tempatan: skuad 100% pemain kelahiran negeri kelab.'}")
P.write_text(t, encoding="utf-8"); print("ok")

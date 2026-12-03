import test from "node:test"
import assert from "node:assert/strict"
import { createHash } from "node:crypto"
import { activate } from "../netlify/lib/lic.mts"
import { mpAction, cleanPack, purgeRooms, CODE_MS, ROOM_MS, type MpStore } from "../netlify/lib/mp.mts"

function fakeStore(): MpStore & { m: Map<string, any> } {
  const m = new Map<string, { v: any; e: number }>(); let n = 0
  const s: any = {
    m,
    async getWithMetadata(k: string) { const x = m.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
    async setJSON(k: string, v: any, o: any = {}) {
      const x = m.get(k)
      if (o.onlyIfNew && x) return { modified: false }
      if (o.onlyIfMatch && (!x || String(x.e) !== o.onlyIfMatch)) return { modified: false }
      m.set(k, { v: structuredClone(v), e: ++n }); return { modified: true }
    },
    async list() { return { blobs: [...m.keys()].map((key) => ({ key })) } },
    async delete(k: string) { m.delete(k) },
  }
  return s
}
const KEY = "PK-ABCD-EFGH-JKLM-NPQR", KEY2 = "PK-BBBB-EFGH-JKLM-NPQR"
const sha = (s: string) => createHash("sha256").update(s).digest("hex")
const D = (n: number) => "device-" + String(n).padStart(12, "0")
const T0 = Date.UTC(2026, 11, 3, 8, 0, 0)
const pack = (o: any = {}) => ({ name: "Kelab A", mgr: "Zonan", tier: 3, kit: ["#112233", "#445566"], form: "4-4-2", players: Array.from({ length: 14 }, (_, i) => ({ id: "p" + i, name: "Pemain " + i, pos: i ? "CM" : "GK", a: { fin: 10 } })), ...o })

async function setup() {
  const lic = fakeStore(), st = fakeStore(), auth: any[] = []
  for (const [i, k] of [[1, KEY], [2, KEY2]] as const) {
    await lic.setJSON("r/" + sha(k), { src: "pk", status: "active", created: 1, devices: [] })
    auth.push({ key: k, deviceId: D(i), token: ((await activate(lic, async () => "invalid", k, D(i))) as any).token, v: "3.0|b1", pack: pack() })
  }
  const call = (b: any, t = T0) => mpAction(lic, st, b, t)
  return { lic, st, auth, call }
}

test("kunci tak sah ditolak; kod 6 aksara tanpa 0 O 1 I", async () => {
  const { auth, call } = await setup()
  assert.equal((await call({ ...auth[0], action: "create", token: "x" })).status, 401)
  for (let i = 0; i < 30; i++) assert.match((await call({ ...auth[0], action: "create" })).body.code, /^[A-HJKMNP-Z2-9]{6}$/)
})
test("sertai: sekali guna, tamat 10 minit, versi mesti sama", async () => {
  const { auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  assert.equal((await call({ ...auth[1], action: "join", code: "ZZZZZZ" })).body.error, "no_room")
  assert.equal((await call({ ...auth[1], action: "join", code: c.code, v: "3.1|x" })).body.error, "version")
  assert.equal((await call({ ...auth[1], action: "join", code: c.code }, T0 + CODE_MS + 1)).body.error, "expired")
  assert.equal((await call({ ...auth[1], action: "join", code: c.code.toLowerCase() })).status, 200)
  assert.equal((await call({ ...auth[1], action: "join", code: c.code })).body.error, "full")
})
test("kunci sama tak boleh jadi host dan kawan, walau peranti lain", async () => {
  const { lic, st, auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  const t2 = ((await activate(lic, async () => "invalid", KEY, D(3))) as any).token
  assert.equal((await call({ ...auth[0], deviceId: D(3), token: t2, action: "join", code: c.code })).body.error, "same_key")
  assert.equal((await call({ ...auth[0], key: KEY.toLowerCase(), action: "join", code: c.code })).body.error, "same_key")
  assert.ok(!JSON.stringify([...st.m.values()]).includes(KEY))
  assert.equal((await call({ ...auth[1], action: "join", code: c.code })).status, 200)   // percubaan gagal tak habiskan kod
})
test("hantar-terima: keadaan host sampai ke kawan, arahan dan Sedia sampai ke host", async () => {
  const { auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  const H = (o: any = {}, t = T0) => call({ action: "host", code: c.code, rt: c.rt, ...o }, t)
  assert.equal((await H()).body.joined, false)
  const j = (await call({ ...auth[1], action: "join", code: c.code })).body
  const G = (o: any = {}, t = T0) => call({ action: "guest", code: c.code, rt: j.rt, ...o }, t)
  assert.equal((await H({ needPack: true })).body.guest.name, "Kelab A")
  await H({ seq: 3, state: { min: 3 } })
  const g = (await G({ since: 0, ready: 1, cmds: [{ n: 1, c: { k: "ment", v: "G" } }, { n: -1, c: {} }, { n: 2, c: "x" }] })).body
  assert.deepEqual(g.state, { min: 3 }); assert.equal(g.seq, 3)
  assert.equal((await G({ since: 3 })).body.state, undefined)       // tiada perubahan, tak dihantar semula
  await G({ ready: 1, cmds: [{ n: 1, c: { k: "ment", v: "G" } }] })
  const h = (await H({}, T0 + 5000)).body
  assert.equal(h.cmds.length, 1); assert.equal(h.ready, 1); assert.equal(h.peerAge, 5000)
  assert.equal((await G({}, T0 + 70000)).body.peerAge, 65000)       // host senyap > 60 saat boleh dikesan
  await call({ action: "leave", code: c.code, rt: j.rt })
  assert.equal((await H()).body.peerLeft, true)
})
test("token bilik: pihak salah atau palsu ditolak; keadaan terlalu besar ditolak", async () => {
  const { auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  const j = (await call({ ...auth[1], action: "join", code: c.code })).body
  assert.equal((await call({ action: "host", code: c.code, rt: "palsu" })).status, 401)
  assert.equal((await call({ action: "host", code: c.code, rt: j.rt })).status, 400)    // kawan tak boleh tulis keadaan
  assert.equal((await call({ action: "host", code: c.code, rt: c.rt, seq: 1, state: "x".repeat(200000) })).status, 413)
})
test("pek dibersihkan: HTML, warna palsu, atribut melampau, id pelik", () => {
  const p = cleanPack(pack({ name: "<img src=x onerror=1>", mgr: "A\u0000<b>", kit: ["red;}x{", "#abcdef"], extra: 1 }))!
  assert.ok(!/[<>]/.test(p.name + p.mgr)); assert.equal(p.kit[0], "#0f8fa8"); assert.equal(p.extra, undefined)
  const q = pack(); (q.players[1] as any).a = { fin: 999, pac: "20" }
  const r = cleanPack(q)!; assert.equal(r.players[1].a.fin, 20); assert.equal(r.players[1].a.pac, 8)
  const bad = pack(); bad.players[2].id = "__proto__<"; assert.equal(cleanPack(bad), null)
  assert.equal(cleanPack(pack({ players: [] })), null)
})
test("bilik lama dibuang", async () => {
  const { st, auth, call } = await setup()
  await call({ ...auth[0], action: "create" })
  assert.equal(await purgeRooms(st, T0 + 1000), 0)
  assert.equal(await purgeRooms(st, T0 + ROOM_MS + 1), 1); assert.equal(st.m.size, 0)
})

test("bilik: pek susunan akhir dihantar bersama Sedia, host ambil yang terkini; data kad dibersihkan", async () => {
  const { auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  const j = (await call({ ...auth[1], action: "join", code: c.code })).body
  const H = (o: any = {}) => call({ action: "host", code: c.code, rt: c.rt, needPack: true, ...o })
  const G = (o: any = {}) => call({ action: "guest", code: c.code, rt: j.rt, ...o })
  let h = (await H()).body
  assert.equal(h.final, false); assert.equal(h.guest.form, "4-4-2")
  assert.equal((await G({ ready: 0 })).body.got, false)
  assert.equal((await G({ ready: 1, pack: { name: "x" } })).body.error, "pack")
  const card = { name: "<b>K</b>", mgr: "A\u0000B", ovr: 500, stars: 9, crest: { shape: "<svg>", txt: "<img>" }, kit: ["red", "#000000"], val: -5, tag: "NEGERI-PANJANG", jahat: 1 }
  assert.equal((await G({ ready: 1, pack: pack({ form: "4-3-3", card }) })).body.got, true)
  assert.equal((await G({ ready: 1 })).body.got, true)               // pek kekal walau tak dihantar semula
  h = (await H()).body
  assert.equal(h.final, true); assert.equal(h.ready, 1); assert.equal(h.guest.form, "4-3-3")
  const k = h.guest.card
  assert.equal(k.name, "bK/b"); assert.equal(k.mgr, "AB"); assert.equal(k.ovr, 99); assert.equal(k.stars, 5); assert.equal(k.val, 0)
  assert.equal(k.crest.shape, "bulat"); assert.equal(k.crest.txt, "img"); assert.equal(k.kit[0], "#0f8fa8"); assert.equal(k.tag.length, 4); assert.ok(!("jahat" in k))
})
test("had 1 jam dikira semula setiap sepak mula, bukan setiap tinjauan", async () => {
  const { st, auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  const j = (await call({ ...auth[1], action: "join", code: c.code })).body
  const H = (o: any, t: number) => call({ action: "host", code: c.code, rt: c.rt, ...o }, t)
  const min = 60 * 1000
  assert.equal((await H({ kick: 1 }, T0 + 50 * min)).status, 200)
  assert.equal((await H({ kick: 1 }, T0 + 100 * min)).status, 200)          // masih dalam 1 jam dari sepak mula pertama
  assert.equal((await H({ kick: 1 }, T0 + 111 * min)).body.error, "no_room")  // kick sama tak segarkan
  assert.equal(await purgeRooms(st, T0 + 100 * min), 0)
  assert.equal((await H({ kick: 2 }, T0 + 105 * min)).status, 200)
  assert.equal((await call({ action: "guest", code: c.code, rt: j.rt }, T0 + 160 * min)).status, 200)
  await call({ action: "leave", code: c.code, rt: c.rt }, T0 + 160 * min)    // leave tak padam kickAt
  assert.equal(await purgeRooms(st, T0 + 164 * min), 0)
  assert.equal(await purgeRooms(st, T0 + 166 * min), 1)
})
test("chat: dibersihkan, had 120 aksara dan 20 mesej, tak berganda, dikosongkan bila keluar", async () => {
  const { st, auth, call } = await setup()
  const c = (await call({ ...auth[0], action: "create" })).body
  const j = (await call({ ...auth[1], action: "join", code: c.code })).body
  const H = (o: any = {}) => call({ action: "host", code: c.code, rt: c.rt, ...o })
  const G = (o: any = {}) => call({ action: "guest", code: c.code, rt: j.rt, ...o })
  const m = { n: 100, x: "  <img src=x>hai\u0007 " + "😀".repeat(200) }
  assert.equal((await G({ chat: [m] })).body.chatN, 100)
  await G({ chat: [m, { n: 99, x: "lama" }, { n: 101, x: "" }, { n: "x", x: "a" }, null] })
  let h = (await H()).body
  assert.equal(h.chat.length, 1)
  assert.ok(h.chat[0].x.startsWith("img src=xhai") && Array.from(h.chat[0].x).length === 120 && !/[<>\u0007]/.test(h.chat[0].x))
  for (let i = 1; i <= 30; i++) await H({ chat: [{ n: i, x: "m" + i }] })
  const g = (await G()).body
  assert.equal(g.chat.length, 20); assert.equal(g.chat[19].x, "m30")
  assert.equal((await H({ chat: Array.from({ length: 50 }, (_, i) => ({ n: 31 + i, x: "banjir" })) })).body.chatN, 35)   // paling banyak 5 sekali hantar
  await call({ action: "leave", code: c.code, rt: j.rt })
  h = (await H()).body
  assert.deepEqual(h.chat, [])
  await call({ action: "leave", code: c.code, rt: c.rt })
  assert.ok(!JSON.stringify([...st.m.values()]).includes("banjir"))
})

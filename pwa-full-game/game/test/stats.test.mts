import test from "node:test"
import assert from "node:assert/strict"
import { parseStat, recordStat, readStats, dayOf, OTHER } from "../netlify/lib/stats.mts"
import { adminAction, countActivated, ACTIVE_SINCE } from "../netlify/lib/admin.mts"

function store(): any {
  const m = new Map<string, { v: any; e: number }>(); let n = 0
  const s: any = { m,
    async getWithMetadata(k: string) { const x = m.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
    async setJSON(k: string, v: any, o: any = {}) { const x = m.get(k); if (o.onlyIfNew && x) return { modified: false }; if (o.onlyIfMatch && (!x || String(x.e) !== o.onlyIfMatch)) return { modified: false }; m.set(k, { v: structuredClone(v), e: ++n }); return { modified: true } },
    async delete(k: string) { m.delete(k) },
    async list(o: { prefix: string }) { return { blobs: [...m.keys()].filter((k) => k.startsWith(o.prefix)).map((key) => ({ key })) } } }
  return s
}
const S = (o: any = {}) => ({ t: "season", st: "Perlis", m: 38, w: 20, d: 8, l: 10, gf: 61, ga: 40, min: 3500, up: 1, dn: 0, ch: 0, cup: 1, via: "pwa", ...o })
const T = (c: string) => c.repeat(16)

test("parseStat: sah, negeri tak dikenali jadi Lain-lain, sampah ditolak", () => {
  assert.equal((parseStat(S()) as any).st, "Perlis")
  assert.equal((parseStat(S({ st: "Narnia" })) as any).st, OTHER)
  assert.equal((parseStat(S({ via: "x" })) as any).via, "pwa")
  assert.equal((parseStat(S({ via: "zip" })) as any).via, "zip")
  for (const bad of [null, 5, "x", {}, { t: "x" }, S({ m: 0, w: 0, d: 0, l: 0, min: 0 }), S({ w: 30 }), S({ gf: -1 }), S({ gf: 1.5 }), S({ gf: "9" }), S({ m: 999 }), S({ min: 100 }), S({ min: 999999 }), S({ cup: 9 }), S({ up: 2 }),
    { t: "open", tok: "xyz" }, { t: "open", tok: 5 }, { t: "open" }]) assert.equal(parseStat(bad as any), null, JSON.stringify(bad))
  assert.ok(parseStat({ t: "open", tok: "0123456789abcdef" }))
})
test("musim: jumlah, ikut negeri, ikut via, ikut hari", async () => {
  const s = store(); const now = Date.UTC(2026, 10, 23, 2)
  await recordStat(s, parseStat(S())! as any, now); await recordStat(s, parseStat(S({ st: "Johor", w: 10, d: 10, l: 18, gf: 30, ga: 50, up: 0, cup: 0, ch: 1, via: "zip" }))! as any, now)
  const a: any = (await s.getWithMetadata("s/agg")).data
  assert.equal(a.seasons, 2); assert.equal(a.m, 76); assert.equal(a.w, 30); assert.equal(a.d, 18); assert.equal(a.l, 28); assert.equal(a.gf, 91); assert.equal(a.ga, 90)
  assert.equal(a.min, 7000); assert.equal(a.up, 1); assert.equal(a.ch, 1); assert.equal(a.cup, 1)
  assert.equal(a.byState.Perlis.seasons, 1); assert.equal(a.byState.Johor.w, 10); assert.equal(a.via.zip, 1); assert.equal(a.days[dayOf(now)].seasons, 2)
})
test("pemain aktif: token sama dikira sekali sehari, token berbeza bertambah, maksimum sehari", async () => {
  const s = store(); const d1 = Date.UTC(2026, 10, 23, 2), d2 = d1 + 864e5
  const o = (c: string, via = "pwa") => parseStat({ t: "open", tok: T(c), via })! as any
  assert.equal(await recordStat(s, o("a"), d1), true); assert.equal(await recordStat(s, o("a"), d1), false)
  await recordStat(s, o("b", "zip"), d1); await recordStat(s, o("c"), d1)
  await recordStat(s, o("a"), d2)
  const r: any = await readStats(s)
  assert.equal(r.days[dayOf(d1)].open, 3); assert.equal(r.days[dayOf(d2)].open, 1); assert.deepEqual(r.maxOpen, { n: 3, day: dayOf(d1) }); assert.equal(r.via.zip, 1)
})
test("token lama dibuang (privasi), data harian lama dipangkas", async () => {
  const s = store(); const base = Date.UTC(2026, 0, 1, 2)
  for (let i = 0; i < 130; i++) await recordStat(s, parseStat({ t: "open", tok: T("a") })! as any, base + i * 864e5)
  const toks = [...s.m.keys()].filter((k: string) => k.startsWith("s/t/"))
  assert.ok(toks.length <= 3, "token lama dibuang: " + toks.length)
  const r: any = await readStats(s); assert.equal(Object.keys(r.days).length, 120)
})
test("tiada data peribadi dalam stor: hanya s/agg dan s/t/ (token hash)", async () => {
  const s = store(); await recordStat(s, parseStat(S())! as any); await recordStat(s, parseStat({ t: "open", tok: T("f") })! as any)
  for (const k of s.m.keys()) assert.match(k, /^s\/(agg|t\/\d{4}-\d{2}-\d{2})$/)
  assert.ok(!/PK-|itch|device/i.test(JSON.stringify([...s.m.values()])))
})
test("admin stats: pulang agregat dan bilangan lesen", async () => {
  const s = store(); await recordStat(s, parseStat(S())! as any); s.m.set("r/abc", { v: { src: "wa", status: "active", created: 1, devices: [] }, e: 99 })
  const r: any = await adminAction(s, { action: "stats" }); assert.equal(r.status, 200); assert.equal(r.body.seasons, 1); assert.equal(r.body.licensesAll, 0, "rekod tanpa label belum dikongsi"); assert.equal(r.body.licenses, 0, "rekod tanpa peranti tak dikira")
  const e: any = await adminAction(store(), { action: "stats" }); assert.equal(e.body.seasons, 0)
})
test("serentak: 6 token berbeza serentak semuanya dikira", async () => {
  const s = store(); const now = Date.UTC(2026, 10, 23, 2)
  await Promise.all(["1", "2", "3", "4", "5", "6"].map((c) => recordStat(s, parseStat({ t: "open", tok: T(c) })! as any, now)))
  const r: any = await readStats(s); assert.equal(r.days[dayOf(now)].open, 6)
})
test("demo tamat: isyarat dikira, medan lain dibuang, ikut hari, tiada kunci baharu", async () => {
  const s = store(); const now = Date.UTC(2026, 10, 23, 2)
  const p = parseStat({ t: "demo", name: "Ali", club: "X", tok: "zzz" }) as any
  assert.deepEqual(p, { t: "demo" })
  await recordStat(s, p, now); await recordStat(s, p, now); await recordStat(s, p, now + 864e5)
  const r: any = await readStats(s)
  assert.equal(r.demo, 3); assert.equal(r.days[dayOf(now)].demo, 2); assert.equal(r.days[dayOf(now + 864e5)].demo, 1); assert.equal(r.seasons, 0)
  for (const k of s.m.keys()) assert.match(k, /^s\/(agg|t\/\d{4}-\d{2}-\d{2})$/)
  assert.equal(JSON.stringify([...s.m.values()]).includes("Ali"), false)
})

test("countActivated: hanya aktif, sejak 22 Nov MYT, bukan revoked, bukan ujian; itch dan wa bersama", () => {
  const at = (ms: number) => [{ at: ms, dev: "x" }]
  const R = [
    { src: "itch", status: "active", label: null, devices: at(ACTIVE_SINCE + 1) },
    { src: "wa", status: "active", label: "Ali", devices: [{ at: ACTIVE_SINCE + 9 }, { at: ACTIVE_SINCE + 99 }] },
    { src: "wa", status: "active", label: "Ujian-Live", devices: at(ACTIVE_SINCE + 1) },
    { src: "wa", status: "revoked", label: "B", devices: at(ACTIVE_SINCE + 1) },
    { src: "wa", status: "active", label: "C", devices: [] },
    { src: "itch", status: "active", label: null, devices: at(ACTIVE_SINCE - 1) },
    { src: "wa", status: "active", label: "Lama", devices: [{ at: ACTIVE_SINCE - 5 }, { at: ACTIVE_SINCE + 5 }] },
    { src: "wa", status: "active", label: "Zonan", devices: at(ACTIVE_SINCE + 1) },
    { src: "wa", status: "active", label: null, devices: at(ACTIVE_SINCE + 1) },   // stok belum dikongsi tapi diaktifkan
  ]
  assert.equal(countActivated(R), 3, "itch + Ali + Zonan; Lama dibuang sebab aktif pertama sebelum tarikh mula")
  assert.equal(countActivated(R, ACTIVE_SINCE, ["zonan"]), 2)
  assert.equal(ACTIVE_SINCE, Date.parse("2026-11-22T00:00:00+08:00"))
})
test("admin stats: licenses = diaktifkan sebenar, label stok dibaca (ujian dibuang)", async () => {
  const s = store(); await adminAction(s, { action: "stock_add", count: 3 })
  const a: any = (await adminAction(s, { action: "claim", label: "ujian-x" })).body, b: any = (await adminAction(s, { action: "claim", label: "Bro" })).body
  const fut = Date.now() < ACTIVE_SINCE ? ACTIVE_SINCE + 1 : Date.now()
  for (const k of [a, b]) { const rk = [...s.m.keys()].find((x: string) => x.startsWith("r/" + k.id)); const v = s.m.get(rk).v; v.devices = [{ id: "d" + k.id, at: fut }]; s.m.set(rk, { v, e: 500 }) }
  const r: any = await adminAction(s, { action: "stats" })
  assert.equal(r.body.licensesAll, 2, "stok belum diambil tak dikira"); assert.equal(r.body.licenses, 1)
})

test("activated + mark_test: tanda ujian keluarkan dari kiraan, boleh dibatal, id tak sah ditolak", async () => {
  const s = store(); await adminAction(s, { action: "stock_add", count: 2 })
  const a: any = (await adminAction(s, { action: "claim", label: "Ali" })).body, b: any = (await adminAction(s, { action: "claim", label: "Aku sendiri" })).body
  const fut = Math.max(Date.now(), ACTIVE_SINCE + 1)
  for (const k of [a, b]) { const rk = [...s.m.keys()].find((x: string) => x.startsWith("r/" + k.id)); const v = s.m.get(rk).v; v.devices = [{ id: "d" + k.id, at: fut }]; s.m.set(rk, { v, e: 500 }) }
  let r: any = (await adminAction(s, { action: "activated" })).body; assert.equal(r.counted, 2); assert.equal(r.rows.length, 2); assert.ok(!JSON.stringify(r).includes("PK-"))
  assert.equal(((await adminAction(s, { action: "mark_test", id: b.id, on: true })) as any).status, 200)
  r = (await adminAction(s, { action: "activated" })).body; assert.equal(r.counted, 1); assert.equal(r.rows.find((x: any) => x.id === b.id).why, "ditanda ujian")
  assert.equal(((await adminAction(s, { action: "stats" })) as any).body.licenses, 1)
  await adminAction(s, { action: "mark_test", id: b.id, on: false }); assert.equal(((await adminAction(s, { action: "stats" })) as any).body.licenses, 2)
  assert.equal(((await adminAction(s, { action: "mark_test", id: "zzz", on: true })) as any).status, 400)
  assert.equal(((await adminAction(s, { action: "mark_test", id: "ffffffffffff", on: true })) as any).status, 404)
})

// ---- Lawatan landing + kunci terjual (26 Nov 2026) ----
import { soldChannel, soldSummary } from "../netlify/lib/admin.mts"
import { readVisits } from "../netlify/lib/stats.mts"
const V = (o: any = {}) => ({ t: "visit", tok: T("a"), src: "tiktok", ev: "view", ...o })

test("parseStat visit: sumber dinormalkan, tak dikenali jadi lain, kosong jadi terus, sampah ditolak", () => {
  assert.equal((parseStat(V()) as any).src, "tiktok")
  assert.equal((parseStat(V({ src: " TikTok " })) as any).src, "tiktok")
  assert.equal((parseStat(V({ src: "<script>" })) as any).src, "lain")
  assert.equal((parseStat(V({ src: "" })) as any).src, "terus")
  assert.equal((parseStat(V({ src: undefined })) as any).src, "terus")
  for (const bad of [V({ tok: "xyz" }), V({ tok: 5 }), V({ ev: "x" }), V({ ev: undefined })]) assert.equal(parseStat(bad as any), null, JSON.stringify(bad))
})
test("lawatan: sesi sama dikira sekali sehari, klik Beli dikira berasingan, ikut sumber dan hari", async () => {
  const s = store(); const d1 = Date.UTC(2026, 10, 26, 2), d2 = d1 + 864e5
  const v = (o: any) => parseStat(V(o))! as any
  assert.equal(await recordStat(s, v({}), d1), true); assert.equal(await recordStat(s, v({}), d1), false)
  assert.equal(await recordStat(s, v({ ev: "buy" }), d1), true); assert.equal(await recordStat(s, v({ ev: "buy" }), d1), false)
  await recordStat(s, v({ tok: T("b"), src: "threads" }), d1); await recordStat(s, v({ tok: T("c"), src: "ngarut" }), d1)
  await recordStat(s, v({}), d2) // token sama hari berikutnya dikira semula
  const a: any = await readVisits(s)
  assert.deepEqual(a.days[dayOf(d1)].tiktok, { v: 1, b: 1 }); assert.deepEqual(a.days[dayOf(d1)].threads, { v: 1, b: 0 }); assert.deepEqual(a.days[dayOf(d1)].lain, { v: 1, b: 0 })
  assert.deepEqual(a.days[dayOf(d2)].tiktok, { v: 1, b: 0 })
  // token disimpan hanya sementara, dan tiada IP/teks bebas dalam agregat
  assert.ok(!JSON.stringify(a).includes(T("a")))
})
test("token lawatan lama dibuang selepas 2 hari", async () => {
  const s = store(); const d1 = Date.UTC(2026, 10, 20, 2)
  await recordStat(s, parseStat(V())! as any, d1)
  assert.ok(s.m.has("v/t/" + dayOf(d1)))
  await recordStat(s, parseStat(V({ tok: T("d") }))! as any, d1 + 2 * 864e5)
  assert.ok(!s.m.has("v/t/" + dayOf(d1)))
})
test("kunci terjual: stripe, WhatsApp, itch; stok kosong/ujian/revoked/itch lama bukan jualan", async () => {
  const since = Date.UTC(2026, 10, 21, 16)
  const R = (o: any) => ({ id: "x".repeat(12), src: "wa", status: "active", label: null, created: Date.UTC(2026, 10, 24), devices: [], ...o })
  assert.equal(soldChannel(R({ label: "stripe abc12345" }), since), "stripe")
  assert.equal(soldChannel(R({ label: "Ali WA" }), since), "wa")
  assert.equal(soldChannel(R({}), since), null, "stok belum diambil")
  assert.equal(soldChannel(R({ label: "ujian-1" }), since), null)
  assert.equal(soldChannel(R({ label: "stripe zzz", status: "revoked" }), since), null, "refund")
  assert.equal(soldChannel(R({ label: "Ali", id: "a".repeat(12) }), since, ["a".repeat(12)]), null, "ditanda ujian")
  assert.equal(soldChannel(R({ src: "itch", devices: [{ at: Date.UTC(2026, 10, 25), dev: "x" }] }), since), "itch")
  assert.equal(soldChannel(R({ src: "itch", devices: [] }), since), null, "itch belum diaktifkan")
  assert.equal(soldChannel(R({ src: "itch", devices: [{ at: Date.UTC(2026, 10, 1), dev: "x" }] }), since), null, "itch sebelum 22 Nov")
  const sm = soldSummary([R({ label: "stripe a", soldAt: Date.UTC(2026, 10, 25, 2) }), R({ label: "stripe b", soldAt: Date.UTC(2026, 10, 25, 3) }), R({ label: "Ali", soldAt: Date.UTC(2026, 10, 26, 2) }), R({})], since)
  assert.deepEqual([sm.total, sm.stripe, sm.wa, sm.itch], [3, 2, 1, 0]); assert.equal(sm.days["2026-11-25"], 2); assert.equal(sm.days["2026-11-26"], 1)
})
test("tindakan stats: dijana lwn terjual lwn diaktifkan berbeza", async () => {
  const s = store()
  await adminAction(s, { action: "stock_add", count: 3 })                      // 3 dijana, 0 terjual
  const c = (await adminAction(s, { action: "claim", label: "stripe cs_test1" })).body as any
  await adminAction(s, { action: "claim", label: "Ali WA" })                   // 2 terjual, stok 1 bebas
  const st: any = (await adminAction(s, { action: "stats" })).body
  assert.equal(st.licensesAll, 2, "stok belum diambil bukan kunci dikongsi"); assert.equal(st.sold.total, 2); assert.equal(st.sold.stripe, 1); assert.equal(st.sold.wa, 1); assert.equal(st.licenses, 0)
  assert.ok(c.key)
})

test("kunci belum dikongsi tak keluar dalam senarai, kiraan atau statistik, walaupun diaktifkan", async () => {
  const s = store(); await adminAction(s, { action: "stock_add", count: 3 })
  const sh: any = (await adminAction(s, { action: "claim", label: "Ali" })).body
  const fut = Date.now() < ACTIVE_SINCE ? ACTIVE_SINCE + 1 : Date.now()
  // satu kunci dikongsi dan satu kunci stok bebas, kedua-duanya diaktifkan
  const free = [...s.m.keys()].filter((x: string) => x.startsWith("p/") && s.m.get(x).v.status === "free")[0].slice(2)
  for (const id of [sh.id, free]) { const rk = [...s.m.keys()].find((x: string) => x.startsWith("r/" + id)); const v = s.m.get(rk).v; v.devices = [{ id: "d" + id, at: fut }]; s.m.set(rk, { v, e: 600 }) }
  const st: any = (await adminAction(s, { action: "stats" })).body
  assert.equal(st.licensesAll, 1); assert.equal(st.licenses, 1); assert.equal(st.sold.total, 1)
  const l: any = (await adminAction(s, { action: "list" })).body; assert.equal(l.count, 1); assert.equal(l.records[0].label, "Ali")
  const a: any = (await adminAction(s, { action: "activated" })).body; assert.equal(a.rows.length, 1); assert.equal(a.counted, 1); assert.equal(a.hidden, 1)
  // dipulangkan ke stok = bukan kunci dikongsi lagi
  assert.equal(((await adminAction(s, { action: "unclaim", id: sh.id })) as any).status, 409, "sudah diaktifkan, tak boleh dipulangkan")
})

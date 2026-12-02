import test from "node:test"
import assert from "node:assert/strict"
import { gzipSync, gunzipSync } from "node:zlib"
import { createHash } from "node:crypto"
import { activate } from "../netlify/lib/lic.mts"
import { cloudAction, purgeRevoked, MAX_BYTES, MIN_GAP_MS, MAX_PER_DAY, KEEP_OLD, PURGE_AFTER_MS, type CloudStore } from "../netlify/lib/cloud.mts"
import { adminAction } from "../netlify/lib/admin.mts"

function fakeStore(): CloudStore & { m: Map<string, { v: any; e: number }> } {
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
    async list({ prefix }: { prefix: string }) { return { blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) } },
    async delete(k: string) { m.delete(k) },
  }
  return s
}
const KEY = "PK-ABCD-EFGH-JKLM-NPQR"
const sha = (s: string) => createHash("sha256").update(s).digest("hex")
const D = (n: number) => "device-" + String(n).padStart(12, "0")
const T0 = Date.UTC(2026, 11, 1, 4, 0, 0)
const enc = (o: unknown) => gzipSync(JSON.stringify(o)).toString("base64")

// Sedia: kunci PK dengan rekod aktif, satu peranti diaktifkan
async function setup(devices = 1) {
  const st = fakeStore()
  st.m.set("r/" + sha(KEY), { v: { src: "wa", status: "active", created: 1, label: "ujian", devices: [] }, e: 1 })
  const toks: string[] = []
  for (let i = 1; i <= devices; i++) toks.push(((await activate(st, async () => "valid", KEY, D(i))) as any).token)
  const req = (i: number, o: any = {}) => ({ key: KEY, deviceId: D(i), token: toks[i - 1], schema: 21, ...o })
  return { st, req, toks }
}
const put = (req: any, i: number, o: any = {}) => ({ ...req(i), action: "put", careerId: "career-aaaa-1111", baseRev: 0, club: "Gombak Rovers", season: 3, data: enc({ x: 1 }), ...o })

test("pengesahan: token salah = 401, kunci dibatalkan = 403, format salah = 400", async () => {
  const { st, req } = await setup()
  assert.equal((await cloudAction(st, { ...req(1, { token: "salah" }), action: "meta" }, T0)).status, 401)
  assert.equal((await cloudAction(st, { ...req(1), key: "x", action: "meta" }, T0)).status, 400)
  assert.equal((await cloudAction(st, { ...req(1), schema: 0, action: "meta" }, T0)).status, 400)
  const k = "r/" + sha(KEY); const r = st.m.get(k)!; st.m.set(k, { v: { ...r.v, status: "revoked" }, e: 99 })
  const out = await cloudAction(st, { ...req(1), action: "meta" }, T0)
  assert.equal(out.status, 403); assert.equal(out.body.error, "revoked")
})

test("naik kali pertama, meta, ambil balik data sama", async () => {
  const { st, req } = await setup()
  assert.deepEqual((await cloudAction(st, { ...req(1), action: "meta" }, T0)).body, { exists: false })
  const r = await cloudAction(st, put(req, 1), T0); assert.equal(r.status, 200); assert.equal(r.body.rev, 1)
  const m = (await cloudAction(st, { ...req(1), action: "meta" }, T0)).body
  assert.equal(m.exists, true); assert.equal(m.rev, 1); assert.equal(m.current.club, "Gombak Rovers"); assert.equal(m.current.season, 3); assert.deepEqual(m.versions, [])
  const g = await cloudAction(st, { ...req(2 > 1 ? 1 : 1), action: "get" }, T0)
  assert.equal(g.status, 200); assert.deepEqual(JSON.parse(gunzipSync(Buffer.from(g.body.data, "base64")).toString()), { x: 1 })
})

test("kunci tak disimpan sebagai teks; hanya hash dalam laluan", async () => {
  const { st, req } = await setup(); await cloudAction(st, put(req, 1), T0)
  assert.ok(![...st.m.keys()].some((k) => k.includes(KEY)) && !JSON.stringify([...st.m.values()]).includes(KEY))
  assert.ok([...st.m.keys()].some((k) => k.startsWith("c/" + sha(KEY) + "/")))
})

test("konflik: semakan lama, kerjaya lain; force menimpa; jangan timpa senyap", async () => {
  const { st, req } = await setup(2)
  await cloudAction(st, put(req, 1), T0)                                                              // rev 1
  const t1 = T0 + MIN_GAP_MS + 1
  const stale = await cloudAction(st, put(req, 2, { baseRev: 0 }), t1)                               // peranti 2 tak tahu rev 1
  assert.equal(stale.status, 409); assert.equal(stale.body.error, "conflict"); assert.equal(stale.body.cloud.rev, 1)
  const other = await cloudAction(st, put(req, 2, { baseRev: 1, careerId: "career-bbbb-2222" }), t1)  // kerjaya baru
  assert.equal(other.status, 409); assert.equal(other.body.error, "conflict")
  const okay = await cloudAction(st, put(req, 2, { baseRev: 1 }), t1); assert.equal(okay.status, 200); assert.equal(okay.body.rev, 2)
  const t2 = t1 + MIN_GAP_MS + 1
  const forced = await cloudAction(st, put(req, 2, { baseRev: 1, careerId: "career-bbbb-2222", force: true }), t2)
  assert.equal(forced.status, 200); assert.equal(forced.body.rev, 3); assert.equal(forced.body.careerId, "career-bbbb-2222")
})

test("serentak: dua peranti naik dari semakan sama, satu menang dan satu dapat konflik; data pemenang utuh", async () => {
  const { st, req } = await setup(2)
  await cloudAction(st, put(req, 1, { data: enc({ w: 0 }) }), T0)
  const t = T0 + MIN_GAP_MS + 1
  const [a, b] = await Promise.all([
    cloudAction(st, put(req, 1, { baseRev: 1, data: enc({ w: "A" }) }), t),
    cloudAction(st, put(req, 2, { baseRev: 1, data: enc({ w: "B" }) }), t),
  ])
  assert.deepEqual([a.status, b.status].sort(), [200, 409])
  const winner = a.status === 200 ? "A" : "B"
  const g = await cloudAction(st, { ...req(1), action: "get" }, t)
  assert.deepEqual(JSON.parse(gunzipSync(Buffer.from(g.body.data, "base64")).toString()), { w: winner })
  assert.equal(g.body.rev, 2)
})

test("had kadar: 1 tulisan setiap 60 saat dan 100 sehari setiap kunci", async () => {
  const { st, req } = await setup()
  await cloudAction(st, put(req, 1), T0)
  const fast = await cloudAction(st, put(req, 1, { baseRev: 1 }), T0 + MIN_GAP_MS - 1000)
  assert.equal(fast.status, 429); assert.equal(fast.body.error, "rate")
  let rev = 1, t = T0, last: any
  for (let i = 0; i < MAX_PER_DAY + 3; i++) { t += MIN_GAP_MS + 1; last = await cloudAction(st, put(req, 1, { baseRev: rev }), t); if (last.status === 200) rev = last.body.rev; else break }
  assert.equal(last.status, 429)
  assert.ok(rev <= MAX_PER_DAY)
  const nextDay = await cloudAction(st, put(req, 1, { baseRev: rev }), T0 + 25 * 3600 * 1000)       // hari baharu UTC+8
  assert.equal(nextDay.status, 200)
})

test("simpan versi semasa + 3 sebelumnya; versi lama dipadam dan boleh dipulihkan", async () => {
  const { st, req } = await setup()
  let rev = 0, t = T0
  for (let i = 1; i <= 6; i++) { t += MIN_GAP_MS + 1; const r = await cloudAction(st, put(req, 1, { baseRev: rev, data: enc({ i }) }), t); assert.equal(r.status, 200); rev = r.body.rev }
  const m = (await cloudAction(st, { ...req(1), action: "meta" }, t)).body
  assert.equal(m.rev, 6); assert.deepEqual(m.versions.map((v: any) => v.rev), [5, 4, 3]); assert.equal(m.versions.length, KEEP_OLD)
  assert.equal([...st.m.keys()].filter((k) => k.includes("/d/")).length, 1 + KEEP_OLD)
  const old = await cloudAction(st, { ...req(1), action: "get", rev: 4 }, t); assert.equal(old.status, 200)
  assert.deepEqual(JSON.parse(gunzipSync(Buffer.from(old.body.data, "base64")).toString()), { i: 4 })
  assert.equal((await cloudAction(st, { ...req(1), action: "get", rev: 2 }, t)).status, 404)
})

test("SCHEMA: klien lama disekat naik dan turun; klien baharu boleh naik atas data lama", async () => {
  const { st, req } = await setup()
  await cloudAction(st, put(req, 1, { schema: 21 }), T0)
  const t = T0 + MIN_GAP_MS + 1
  const oldPut = await cloudAction(st, put(req, 1, { schema: 20, baseRev: 1 }), t); assert.equal(oldPut.body.error, "schema_old"); assert.equal(oldPut.body.cloudSchema, 21)
  const oldGet = await cloudAction(st, { ...req(1), schema: 20, action: "get" }, t); assert.equal(oldGet.body.error, "schema_old")
  const up = await cloudAction(st, put(req, 1, { schema: 22, baseRev: 1 }), t); assert.equal(up.status, 200)
  assert.equal((await cloudAction(st, { ...req(1), schema: 22, action: "get", rev: 1 }, t)).status, 200)   // data lama masih boleh dibuka klien baharu
})

test("had saiz 2 MB termampat, mesti gzip dan base64 sah", async () => {
  const { st, req } = await setup()
  const tooBig = Buffer.concat([gzipSync("x"), Buffer.alloc(MAX_BYTES, 1)]).toString("base64")
  assert.equal((await cloudAction(st, put(req, 1, { data: tooBig }), T0)).status, 413)
  assert.equal((await cloudAction(st, put(req, 1, { data: Buffer.from("bukan gzip bukan gzip bukan").toString("base64") }), T0)).status, 400)
  assert.equal((await cloudAction(st, put(req, 1, { data: "!!!bukan base64!!!" }), T0)).status, 400)
  assert.equal((await cloudAction(st, put(req, 1, { data: 5 }), T0)).status, 400)
  assert.equal((await cloudAction(st, put(req, 1, { careerId: "a b" }), T0)).status, 400)
  const justOk = Buffer.concat([gzipSync(Buffer.alloc(10)), Buffer.alloc(MAX_BYTES - gzipSync(Buffer.alloc(10)).length)]).toString("base64")
  assert.equal((await cloudAction(st, put(req, 1, { data: justOk }), T0)).status, 200)
  assert.ok(st.m.size >= 1)
})

test("padam: awan kosong; peranti lain yang ingat semakan N ditanya dulu (cloud_deleted), bukan naik senyap", async () => {
  const { st, req } = await setup(2)
  await cloudAction(st, put(req, 1), T0)
  assert.equal((await cloudAction(st, { ...req(1), action: "delete" }, T0)).status, 200)
  assert.deepEqual((await cloudAction(st, { ...req(2), action: "meta" }, T0)).body, { exists: false })
  assert.equal([...st.m.keys()].filter((k) => k.startsWith("c/")).length, 0)
  const t = T0 + MIN_GAP_MS + 1
  const r = await cloudAction(st, put(req, 2, { baseRev: 1 }), t); assert.equal(r.status, 409); assert.equal(r.body.error, "cloud_deleted")
  assert.equal((await cloudAction(st, put(req, 2, { baseRev: 1, force: true }), t)).status, 200)       // pemain setuju naik semula
  assert.equal((await cloudAction(st, { ...req(1), action: "get", rev: 1 }, t)).status, 200)
})

test("tindakan tak dikenali = 400; dua kunci tak berkongsi data", async () => {
  const { st, req } = await setup()
  assert.equal((await cloudAction(st, { ...req(1), action: "x" }, T0)).status, 400)
  await cloudAction(st, put(req, 1), T0)
  const K2 = "PK-WXYZ-2345-6789-ABCD"
  st.m.set("r/" + sha(K2), { v: { src: "wa", status: "active", created: 1, devices: [] }, e: 1 })
  const tok = ((await activate(st, async () => "valid", K2, D(9))) as any).token
  assert.deepEqual((await cloudAction(st, { key: K2, deviceId: D(9), token: tok, schema: 21, action: "meta" }, T0)).body, { exists: false })
})

test("purge: cap revokedAt dahulu, padam selepas 30 hari, unrevoke memulihkan, kunci aktif tak disentuh", async () => {
  const { st, req } = await setup(); const rk = "r/" + sha(KEY)
  await cloudAction(st, put(req, 1), T0)
  assert.deepEqual(await purgeRevoked(st, T0), { stamped: 0, purged: 0, cleared: 0 })                 // aktif: tiada apa
  const r = st.m.get(rk)!; st.m.set(rk, { v: { ...r.v, status: "revoked" }, e: 50 })                    // dibatalkan tanpa revokedAt (rekod lama)
  assert.deepEqual(await purgeRevoked(st, T0 + 1000), { stamped: 1, purged: 0, cleared: 0 })
  assert.equal(st.m.get(rk)!.v.revokedAt, T0 + 1000)
  assert.equal((await purgeRevoked(st, T0 + PURGE_AFTER_MS - 1)).purged, 0)                              // belum 30 hari
  assert.ok([...st.m.keys()].some((k) => k.startsWith("c/")))
  assert.equal((await purgeRevoked(st, T0 + 1000 + PURGE_AFTER_MS + 1)).purged, 1)
  assert.equal([...st.m.keys()].filter((k) => k.startsWith("c/")).length, 0)
  assert.equal((await purgeRevoked(st, T0 + 2 * PURGE_AFTER_MS)).purged, 0)                              // tak ulang
  assert.ok(st.m.get(rk)!.v.cloudPurged)
})

test("admin: revoke cap revokedAt, unrevoke padam penanda supaya data awan tak dipadam", async () => {
  const { st, req } = await setup(); await cloudAction(st, put(req, 1), T0)
  const adm: any = st
  const rv = await adminAction(adm, { action: "revoke", key: KEY }); assert.equal(rv.status, 200)
  const rec = st.m.get("r/" + sha(KEY))!.v; assert.equal(rec.status, "revoked"); assert.ok(rec.revokedAt > 0)
  await purgeRevoked(st, rec.revokedAt + PURGE_AFTER_MS - 5000)
  assert.ok([...st.m.keys()].some((k) => k.startsWith("c/")))                                           // belum 30 hari
  await adminAction(adm, { action: "unrevoke", key: KEY })
  const back = st.m.get("r/" + sha(KEY))!.v; assert.equal(back.status, "active"); assert.equal(back.revokedAt, undefined)
  await purgeRevoked(st, rec.revokedAt + 2 * PURGE_AFTER_MS)
  assert.ok([...st.m.keys()].some((k) => k.startsWith("c/")))                                           // data awan kekal selepas unrevoke
})

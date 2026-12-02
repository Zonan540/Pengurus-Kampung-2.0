import test from "node:test"
import assert from "node:assert/strict"
import { activate, check, parseKey, newLicenseKey, MAX_DEVICES, cleanVia, type Store } from "../netlify/lib/lic.mts"
import { CORS, preflight, jsonCors } from "../netlify/lib/cors.mts"

function fakeStore(): Store & { m: Map<string, { v: any; e: number }>; hook?: () => void } {
  const m = new Map<string, { v: any; e: number }>(); let n = 0
  const s: any = {
    m,
    async getWithMetadata(k: string) { const x = m.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
    async setJSON(k: string, v: any, o: any = {}) {
      if (s.hook) { const h = s.hook; s.hook = undefined; h() }
      const x = m.get(k)
      if (o.onlyIfNew && x) return { modified: false }
      if (o.onlyIfMatch && (!x || String(x.e) !== o.onlyIfMatch)) return { modified: false }
      m.set(k, { v: structuredClone(v), e: ++n }); return { modified: true }
    },
  }
  return s
}
const KEY = "htYoAChPEDTdOutxZZFYuWLW4ydKCysqaEwB83KU"
const D = (n: number) => "device-" + String(n).padStart(12, "0")
const okV = async () => "valid" as const

test("parseKey: kunci mentah, pautan, PK, sampah", () => {
  assert.equal(parseKey(KEY)?.kind, "itch")
  assert.equal(parseKey(`https://zonan540.itch.io/pengurus-kampung/download/${KEY}?x=1`)?.key, KEY)
  assert.equal(parseKey(" pk-abcd-efgh-jklm-npqr ")?.key, "PK-ABCD-EFGH-JKLM-NPQR")
  for (const bad of ["", "abc", 5, null, "PK-ABC", "x".repeat(400), "a b!"]) assert.equal(parseKey(bad as any), null)
  assert.match(newLicenseKey(), /^PK-[A-Z0-9]{4}(-[A-Z0-9]{4}){3}$/); assert.ok(parseKey(newLicenseKey()))
})
test("itch: kunci sah diaktifkan, kunci palsu ditolak, itch tumbang bukan 'palsu'", async () => {
  const s = fakeStore()
  assert.equal((await activate(s, async () => "invalid", KEY, D(1)) as any).error, "invalid")
  assert.equal((await activate(s, async () => "error", KEY, D(1)) as any).error, "itch_unavailable")
  assert.equal(s.m.size, 0)
  const r = await activate(s, okV, KEY, D(1)); assert.ok(r.ok)
  assert.equal((await check(s, KEY, D(1), (r as any).token) as any).status, "ok")
})
test("kunci disimpan sebagai hash, bukan teks biasa", async () => {
  const s = fakeStore(); await activate(s, okV, KEY, D(1))
  assert.ok(![...s.m.keys()].some((k) => k.includes(KEY)) && !JSON.stringify([...s.m.values()]).includes(KEY))
})
test("had tiga peranti (2.11.2); peranti sama aktif semula tak makan slot", async () => {
  const s = fakeStore()
  assert.equal(MAX_DEVICES, 3)
  for (const i of [1, 2, 3]) assert.ok((await activate(s, okV, KEY, D(i), i === 3 ? "zip" : "pwa")).ok)
  assert.equal((await activate(s, okV, KEY, D(4)) as any).error, "device_limit")
  const again = await activate(s, async () => { throw new Error("tak patut panggil itch") }, KEY, D(1)); assert.ok(again.ok)
})
test("token lama peranti sama tak sah selepas aktif semula; peranti lain tak sah", async () => {
  const s = fakeStore(); const a = (await activate(s, okV, KEY, D(1))) as any; const b = (await activate(s, okV, KEY, D(1))) as any
  assert.equal((await check(s, KEY, D(1), a.token) as any).status, "unknown")
  assert.equal((await check(s, KEY, D(1), b.token) as any).status, "ok")
  assert.equal((await check(s, KEY, D(2), b.token) as any).status, "unknown")
})
test("revoke: check dan activate beritahu 'revoked'", async () => {
  const s = fakeStore(); const a = (await activate(s, okV, KEY, D(1))) as any
  const [k, v] = [...s.m.entries()][0]; s.m.set(k, { v: { ...v.v, status: "revoked" }, e: 99 })
  assert.equal((await check(s, KEY, D(1), a.token) as any).status, "revoked")
  assert.equal((await activate(s, okV, KEY, D(2)) as any).error, "revoked")
})
test("PK: tiada rekod = tak sah; rekod wujud boleh diaktifkan", async () => {
  const s = fakeStore(); const pk = "PK-ABCD-EFGH-JKLM-NPQR"
  assert.equal((await activate(s, okV, pk, D(1)) as any).error, "invalid")
  const { createHash } = await import("node:crypto")
  s.m.set("r/" + createHash("sha256").update(pk).digest("hex"), { v: { src: "wa", status: "active", created: 1, devices: [] }, e: 1 })
  assert.ok((await activate(s, okV, pk, D(1))).ok)
})
test("serentak: dua peranti baru berlumba, tak lebih had dan tiada yang hilang", async () => {
  const s = fakeStore(); await activate(s, okV, KEY, D(1))
  const rs = await Promise.all([2, 3, 4, 5].map((i) => activate(s, okV, KEY, D(i))))
  const [, v] = [...s.m.entries()][0]
  assert.ok(v.v.devices.length <= MAX_DEVICES)
  assert.equal(rs.filter((r) => r.ok).length, v.v.devices.length - 1)
})
test("konflik tulis: cuba semula dan berjaya", async () => {
  const s = fakeStore(); await activate(s, okV, KEY, D(1))
  s.hook = () => { const [k, v] = [...s.m.entries()][0]; s.m.set(k, { v: v.v, e: v.e + 100 }) }
  assert.ok((await activate(s, okV, KEY, D(2))).ok)
})
test("input buruk tak crash", async () => {
  const s = fakeStore()
  for (const [a, b] of [[undefined, undefined], [KEY, "x"], [KEY, 5], ["{}", D(1)]] as any) assert.equal((await activate(s, okV, a, b) as any).error, "format")
  assert.equal(((await check(s, KEY, D(1), undefined)) as any).error, "format")
})

import { adminAction } from "../netlify/lib/admin.mts"
function adminStore() { const s: any = fakeStore(); s.list = async ({ prefix }: any) => ({ blobs: [...s.m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) }); return s }
test("admin: gen jana kunci PK unik, hanya hash disimpan, boleh diaktifkan", async () => {
  const s = adminStore(); const r: any = await adminAction(s, { action: "gen", count: 3, labels: ["a", "b", "c"] })
  assert.equal(r.status, 200); assert.equal(new Set(r.body.keys.map((x: any) => x.key)).size, 3)
  assert.ok(!JSON.stringify([...s.m.entries()]).includes(r.body.keys[0].key))
  assert.ok((await activate(s, okV, r.body.keys[0].key, D(1))).ok)
  assert.equal(((await adminAction(s, { action: "gen", count: 0 })) as any).status, 400)
  assert.equal(((await adminAction(s, { action: "gen", count: 101 })) as any).status, 400)
})
test("admin: revoke mengunci check, unrevoke memulihkan, reset kosongkan peranti, cari ikut id", async () => {
  const s = adminStore(); const { body }: any = await adminAction(s, { action: "gen", count: 1, labels: ["x"] }); const { key, id } = body.keys[0]
  const a: any = await activate(s, okV, key, D(1)); await activate(s, okV, key, D(2)); await activate(s, okV, key, D(3))
  assert.equal(((await adminAction(s, { action: "revoke", id })) as any).body.status, "revoked")
  assert.equal((await check(s, key, D(1), a.token) as any).status, "revoked")
  assert.equal((await activate(s, okV, key, D(4)) as any).error, "revoked")
  await adminAction(s, { action: "unrevoke", key })
  assert.equal(((await adminAction(s, { action: "info", key })) as any).body.devices.length, 3)
  assert.equal((await activate(s, okV, key, D(4)) as any).error, "device_limit")
  assert.equal(((await adminAction(s, { action: "reset", key })) as any).body.devices.length, 0)
  assert.ok((await activate(s, okV, key, D(4))).ok)
})
test("admin: list tak dedah kunci; id/kunci tak wujud = 404; id pendek ditolak", async () => {
  const s = adminStore(); await adminAction(s, { action: "gen", count: 2, labels: ["A", "B"] })
  await adminAction(s, { action: "gen", count: 1 })   // tanpa label = belum dikongsi, tak dipapar
  const l: any = await adminAction(s, { action: "list" }); assert.equal(l.body.count, 2); assert.ok(!JSON.stringify(l.body).match(/PK-/))
  assert.equal(((await adminAction(s, { action: "revoke", id: "ffffffffffff" })) as any).status, 404)
  assert.equal(((await adminAction(s, { action: "revoke", id: "ab" })) as any).status, 404)
  assert.equal(((await adminAction(s, { action: "xx" })) as any).status, 400)
})
test("admin: revoke kunci itch yang belum diaktifkan menghalang aktivasi kemudian", async () => {
  const s = adminStore()
  assert.equal(((await adminAction(s, { action: "revoke", key: KEY })) as any).body.status, "revoked")
  assert.equal((await activate(s, async () => { throw new Error("tak patut") }, KEY, D(1)) as any).error, "revoked")
})

test("stok: stock_add, claim ikut turutan, label wajib, stok habis 409", async () => {
  const s = adminStore()
  assert.equal(((await adminAction(s, { action: "stock_add", count: 3 })) as any).body.added, 3)
  assert.equal(((await adminAction(s, { action: "stock" })) as any).body.free, 3)
  assert.equal(((await adminAction(s, { action: "claim", label: "  " })) as any).status, 400)
  const c: any = await adminAction(s, { action: "claim", label: "Bro Ali" }); assert.equal(c.status, 200); assert.equal(c.body.left, 2)
  assert.ok((await activate(s, okV, c.body.key, D(1))).ok, "kunci stok boleh diaktifkan")
  const st: any = (await adminAction(s, { action: "stock" })).body
  assert.equal(st.free, 2); assert.equal(st.sent[0].label, "Bro Ali"); assert.equal(st.sent[0].key, c.body.key)
  await adminAction(s, { action: "claim", label: "b" }); await adminAction(s, { action: "claim", label: "c" })
  assert.equal(((await adminAction(s, { action: "claim", label: "d" })) as any).status, 409)
})
test("stok: 5 tuntutan serentak untuk 3 kunci = tepat 3 berjaya, kunci berbeza", async () => {
  const s = adminStore(); await adminAction(s, { action: "stock_add", count: 3 })
  const rs: any[] = await Promise.all([1, 2, 3, 4, 5].map((i) => adminAction(s, { action: "claim", label: "p" + i })))
  const ok = rs.filter((r) => r.status === 200)
  assert.equal(ok.length, 3); assert.equal(new Set(ok.map((r) => r.body.key)).size, 3)
  assert.equal(rs.filter((r) => r.status === 409).length, 2)
})
test("stok: unclaim sebelum aktivasi memulangkan; selepas aktivasi ditolak; list tak dedah kunci tetapi ada label", async () => {
  const s = adminStore(); await adminAction(s, { action: "stock_add", count: 2 })
  const a: any = (await adminAction(s, { action: "claim", label: "A" })).body, b: any = (await adminAction(s, { action: "claim", label: "B" })).body
  assert.equal(((await adminAction(s, { action: "unclaim", id: a.id })) as any).status, 200)
  assert.equal(((await adminAction(s, { action: "stock" })) as any).body.free, 1)
  await activate(s, okV, b.key, D(1))
  assert.equal(((await adminAction(s, { action: "unclaim", id: b.id })) as any).status, 409)
  assert.equal(((await adminAction(s, { action: "unclaim", id: "ffffffffffff" })) as any).status, 404)
  const l: any = (await adminAction(s, { action: "list" })).body
  assert.ok(!JSON.stringify(l).includes("PK-")); assert.ok(l.records.some((r: any) => r.label === "B" && r.devices.length === 1))
  const again: any = (await adminAction(s, { action: "claim", label: "C" })).body; assert.equal(again.key, a.key, "kunci dipulangkan boleh dituntut semula")
})

test("via: zip atau pwa dicatat, nilai lain dibuang, tiada kesan pada lesen", async () => {
  const s = fakeStore()
  assert.equal(cleanVia("zip"), "zip"); assert.equal(cleanVia("pwa"), "pwa")
  for (const bad of ["x", 5, null, undefined, {}]) assert.equal(cleanVia(bad), undefined)
  assert.ok((await activate(s, okV, KEY, D(1), "zip")).ok); assert.ok((await activate(s, okV, KEY, D(2), "<script>")).ok)
  const [, v] = [...s.m.entries()][0]
  assert.deepEqual(v.v.devices.map((d: any) => d.via), ["zip", undefined])
})
test("CORS: preflight OPTIONS 204 dengan pengepala; POST biasa tak ditangkap; jawapan JSON bawa CORS", async () => {
  const pf = preflight(new Request("https://x/api/activate", { method: "OPTIONS" }))!
  assert.equal(pf.status, 204)
  assert.equal(pf.headers.get("access-control-allow-origin"), "*")
  assert.match(pf.headers.get("access-control-allow-methods")!, /POST/)
  assert.match(pf.headers.get("access-control-allow-headers")!, /content-type/i)
  assert.equal(preflight(new Request("https://x/api/activate", { method: "POST" })), null)
  const r = jsonCors({ error: "x" }, 403)
  assert.equal(r.status, 403); assert.equal(r.headers.get("access-control-allow-origin"), "*"); assert.equal(r.headers.get("cache-control"), "no-store")
  assert.ok(!("Access-Control-Allow-Credentials" in CORS))
})

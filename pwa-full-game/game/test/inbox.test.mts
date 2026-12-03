import test from "node:test"
import assert from "node:assert/strict"
import { fulfil } from "../netlify/lib/pay.mts"
import { adminAction, ACTIVE_SINCE } from "../netlify/lib/admin.mts"
import { activate } from "../netlify/lib/lic.mts"
import { inboxImport, GAP_FROM } from "../netlify/lib/inbox.mts"

function fakeStore() {
  const m = new Map<string, { v: any; e: number }>(); let n = 0
  const s: any = { m,
    async getWithMetadata(k: string) { const x = m.get(k); return x ? { data: structuredClone(x.v), etag: String(x.e) } : null },
    async setJSON(k: string, v: any, o: any = {}) {
      const x = m.get(k)
      if (o.onlyIfNew && x) return { modified: false }
      if (o.onlyIfMatch && (!x || String(x.e) !== o.onlyIfMatch)) return { modified: false }
      m.set(k, { v: structuredClone(v), e: ++n }); return { modified: true }
    },
    async delete(k: string) { m.delete(k) },
    async list({ prefix }: { prefix: string }) { return { blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) } } }
  return s
}
const env = { stripeKey: "rk_test_x", resendKey: "re_x", siteUrl: "https://pengurus-kampung.com" }
const ev = (id = "cs_test_AAA111", over: any = {}, extra: any = {}) => ({ id: "evt_1", type: "checkout.session.completed", ...extra,
  data: { object: { id, payment_status: "paid", amount_total: 900, currency: "myr", customer_details: { email: "pembeli@contoh.my" }, metadata: { lang: "ms" }, ...over } } })
function mailer(fail = 0) { let f = fail; return (async () => (f-- > 0 ? new Response("x", { status: 500 }) : new Response("{}", { status: 200 }))) as any }
const inbox = async (s: any) => (await adminAction(s, { action: "inbox" })).body as any

test("inbox: bayaran berjaya masuk sekali sahaja, tanpa e-mel pembeli, jumlah ada", async () => {
  const s = fakeStore(); await adminAction(s, { action: "inbox" })
  await fulfil(s, mailer(), env, ev()); await fulfil(s, mailer(), env, ev())
  const b = await inbox(s); assert.equal(b.entries.length, 1); assert.equal(b.entries[0].t, "pay"); assert.equal(b.entries[0].amt, 900)
  assert.equal(b.unread, 1); assert.ok(!JSON.stringify(b).match(/pembeli@contoh|@/), "tiada e-mel")
})
test("inbox: mod ujian Stripe ditanda dan tak dikira belum dibaca", async () => {
  const s = fakeStore(); await adminAction(s, { action: "inbox" })
  await fulfil(s, mailer(), env, ev("cs_test_T1", {}, { livemode: false })); await fulfil(s, mailer(), env, ev("cs_live_L1", {}, { livemode: true }))
  const b = await inbox(s); assert.equal(b.entries.length, 2); assert.equal(b.unread, 1); assert.equal(b.entries.filter((e: any) => e.test).length, 1)
})
test("inbox: e-mel gagal jadi kegagalan terbuka, selesai sendiri bila percubaan seterusnya berjaya", async () => {
  const s = fakeStore(); await adminAction(s, { action: "inbox" })
  await assert.rejects(fulfil(s, mailer(1), env, ev("cs_live_F1", {}, { livemode: true })))
  let b = await inbox(s); assert.equal(b.open, 1); assert.equal(b.entries[0].t, "fail"); assert.equal(b.entries[0].st, "open"); assert.match(b.entries[0].why, /resend/)
  assert.ok(!JSON.stringify(b).includes("@"))
  await fulfil(s, mailer(), env, ev("cs_live_F1", {}, { livemode: true }))
  b = await inbox(s); assert.equal(b.open, 0); assert.equal(b.entries.find((e: any) => e.t === "fail").st, "auto")
})
test("inbox: kegagalan boleh ditanda Selesai; baca satu dan semua", async () => {
  const s = fakeStore(); await adminAction(s, { action: "inbox" })
  await assert.rejects(fulfil(s, mailer(1), env, ev("cs_live_F2", {}, { livemode: true }))); await fulfil(s, mailer(), env, ev("cs_live_P2", {}, { livemode: true }))
  let b = await inbox(s); const f = b.entries[0]; assert.equal(f.t, "fail")
  await adminAction(s, { action: "inbox_done", id: f.id }); b = await inbox(s); assert.equal(b.open, 0)
  const p = b.entries.find((e: any) => e.t === "pay" && !e.read); assert.ok(p)
  await adminAction(s, { action: "inbox_read", id: p.id }); b = await inbox(s); assert.equal(b.entries.find((e: any) => e.id === p.id).read, true)
  await adminAction(s, { action: "inbox_read", all: true }); assert.equal((await inbox(s)).unread, 0)
  assert.equal(((await adminAction(s, { action: "inbox_read", id: "../x" })).body as any).n, 0, "id tak sah ditolak")
})
test("inbox: refund penuh masuk dengan jumlah", async () => {
  const s = fakeStore(); await adminAction(s, { action: "inbox" })
  await fulfil(s, mailer(), env, ev("cs_live_R1", { payment_intent: "pi_R1" }, { livemode: true }))
  await fulfil(s, mailer(), env, { id: "evt_r", type: "charge.refunded", data: { object: { payment_intent: "pi_R1", refunded: true, amount: 900, amount_refunded: 900, currency: "myr", livemode: true } } })
  const b = await inbox(s); const r = b.entries.find((e: any) => e.t === "refund"); assert.ok(r); assert.equal(r.amt, 900)
})
test("inbox: Inbox rosak tak ganggu bayaran (webhook tetap berjaya)", async () => {
  const s = fakeStore(), orig = s.setJSON.bind(s)
  s.setJSON = async (k: string, v: any, o: any) => { if (k.startsWith("n/")) throw new Error("blobs down"); return orig(k, v, o) }
  assert.equal(await fulfil(s, mailer(), env, ev("cs_live_OK", {}, { livemode: true })), "done")
})
const okV = async () => "valid" as const
const D = (n: number) => "dev-" + String(n).repeat(16)
test("inbox: aktivasi pertama itch sahaja; peranti kedua tak; kunci ditanda Ujian tak dipapar", async () => {
  const s = fakeStore(); await adminAction(s, { action: "inbox" })
  const k1 = "A".repeat(24), k2 = "B".repeat(24)
  await activate(s, okV as any, k1, D(1)); await activate(s, okV as any, k1, D(2)); await activate(s, okV as any, k2, D(3))
  let b = await inbox(s); assert.equal(b.entries.filter((e: any) => e.t === "itch").length, 2); assert.equal(b.unread, 2)
  await adminAction(s, { action: "mark_test", id: b.entries[0].item, on: true }); b = await inbox(s); assert.equal(b.entries.length, 1)
})
test("inbox: import sekali sahaja, ditanda sudah dibaca; sebelum 22 Nov tak diimport", async () => {
  const s = fakeStore()
  s.m.set("o/cs_old_1", { v: { status: "sent", at: GAP_FROM - 864e5, key: "PK-X", emailed: true }, e: 1 })
  s.m.set("o/cs_old_2", { v: { status: "sent", at: GAP_FROM - 2 * 864e5, key: "PK-Y", emailed: true, refunded: true, refundedAt: GAP_FROM - 864e5 }, e: 1 })
  s.m.set("o/cs_pending", { v: { status: "pending", at: 1 }, e: 1 })
  s.m.set("r/" + "a".repeat(64), { v: { src: "itch", status: "active", devices: [{ at: ACTIVE_SINCE + 5 }] }, e: 1 })
  s.m.set("r/" + "b".repeat(64), { v: { src: "itch", status: "active", devices: [{ at: ACTIVE_SINCE - 5 }] }, e: 1 })
  const b = await inbox(s); assert.equal(b.entries.length, 4, "2 pay + 1 refund + 1 itch"); assert.equal(b.unread, 0); assert.ok(b.entries.every((e: any) => e.read))
  assert.equal((await inboxImport(s, ACTIVE_SINCE)).already, true); assert.equal((await inbox(s)).entries.length, 4)
})

test("inbox: tempoh tertimpa diisi semula sekali sebagai belum dibaca, walaupun import lama dah jalan", async () => {
  const s = fakeStore()
  s.m.set("x/inbox-import", { v: { at: 1 }, e: 1 })
  s.m.set("n/pay:cs_live_ada", { v: { t: "pay", at: GAP_FROM - 5000, read: true, amt: 900, label: "stripe live_ada", test: false }, e: 1 })
  s.m.set("o/cs_live_ada", { v: { status: "sent", at: GAP_FROM - 5000, key: "PK-A" }, e: 1 })
  s.m.set("o/cs_live_gap", { v: { status: "sent", at: GAP_FROM + 5000, key: "PK-B" }, e: 1 })
  s.m.set("o/cs_live_rfd", { v: { status: "sent", at: GAP_FROM - 864e5, key: "PK-C", refunded: true, refundedAt: GAP_FROM + 9000 }, e: 1 })
  const b = await inbox(s)
  const get = (id: string) => b.entries.find((e: any) => e.id === id)
  assert.equal(get("pay:cs_live_gap").read, false); assert.equal(get("ref:cs_live_rfd").read, false)
  assert.equal(get("pay:cs_live_rfd").read, true); assert.equal(get("pay:cs_live_ada").amt, 900, "entri asal tak ditimpa")
  assert.equal(b.unread, 2); assert.equal(b.entries.length, 4)
  await adminAction(s, { action: "inbox_read", all: true }); assert.equal((await inbox(s)).unread, 0, "tak jadi belum dibaca semula")
})

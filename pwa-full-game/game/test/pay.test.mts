import test from "node:test"
import assert from "node:assert/strict"
import { createHmac } from "node:crypto"
import { checkoutParams, createCheckout, amountOk, priceSen, PRICE_SWITCH_MS, verifySignature, fulfil, emailContent, PRICE_SEN } from "../netlify/lib/pay.mts"
import { adminAction } from "../netlify/lib/admin.mts"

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
    async list({ prefix }: { prefix: string }) { return { blobs: [...m.keys()].filter((k) => k.startsWith(prefix)).map((key) => ({ key })) } } }
  return s
}
const env = { stripeKey: "rk_test_x", resendKey: "re_x", siteUrl: "https://pengurus-kampung.com" }
const ev = (id = "cs_test_AAA111", over: any = {}, type = "checkout.session.completed") => ({ id: "evt_1", type,
  data: { object: { id, payment_status: "paid", amount_total: 900, currency: "myr", customer_details: { email: "a@b.my" }, metadata: { lang: "ms" }, ...over } } })
function mailer(fail = 0) {
  const calls: any[] = []; let f = fail
  const fn = async (url: string, init?: any) => { calls.push({ url, init }); if (f-- > 0) return new Response("x", { status: 500 }); return new Response("{}", { status: 200 }) }
  return { fn: fn as any, calls }
}

test("checkout: FPX+kad, MYR 900, URL kejayaan, lang dan sumber", () => {
  const p = checkoutParams(env.siteUrl, "en", "tiktok")
  assert.equal(p.get("line_items[0][price_data][currency]"), "myr")
  assert.equal(p.get("line_items[0][price_data][unit_amount]"), String(PRICE_SEN)); assert.equal(PRICE_SEN, 900)
  assert.equal(p.get("payment_method_types[0]"), null)
  assert.equal(p.get("success_url"), "https://pengurus-kampung.com/terima-kasih/")
  assert.equal(p.get("metadata[lang]"), "en"); assert.equal(p.get("metadata[src]"), "tiktok")
  const q = checkoutParams(env.siteUrl, "zz", "<script>")
  assert.equal(q.get("metadata[lang]"), "ms"); assert.equal(q.get("metadata[src]"), null)
})
test("harga: RM9 sehingga 31 Dis 2026 23:59:59.999 MYT, RM15 mulai 1 Jan 2027 00:00 MYT", () => {
  assert.equal(PRICE_SWITCH_MS, Date.UTC(2026, 11, 31, 16, 0, 0))
  assert.equal(priceSen(PRICE_SWITCH_MS - 1), 900)
  assert.equal(priceSen(PRICE_SWITCH_MS), 1500)
  assert.equal(priceSen(Date.UTC(2026, 10, 30)), 900)
  assert.equal(priceSen(Date.UTC(2028, 0, 1)), 1500)
  assert.equal(checkoutParams(env.siteUrl, "ms", null, PRICE_SWITCH_MS - 1).get("line_items[0][price_data][unit_amount]"), "900")
  assert.equal(checkoutParams(env.siteUrl, "ms", null, PRICE_SWITCH_MS).get("line_items[0][price_data][unit_amount]"), "1500")
})
test("createCheckout: harga ditetapkan pada saat sesi dicipta (now disuntik)", async () => {
  let body = ""
  const cap = (async (_u: string, init: any) => { body = String(init.body); return Response.json({ url: "https://checkout.stripe.com/c/pay/x" }) }) as any
  await createCheckout(cap, env, "ms", null, PRICE_SWITCH_MS - 1000)
  assert.equal(new URLSearchParams(body).get("line_items[0][price_data][unit_amount]"), "900")
  await createCheckout(cap, env, "ms", null, PRICE_SWITCH_MS + 1000)
  assert.equal(new URLSearchParams(body).get("line_items[0][price_data][unit_amount]"), "1500")
})
test("createCheckout: pulangkan url, ralat Stripe dilempar", async () => {
  const ok = async () => Response.json({ url: "https://checkout.stripe.com/c/pay/x" })
  assert.equal(await createCheckout(ok as any, env, "ms", null), "https://checkout.stripe.com/c/pay/x")
  await assert.rejects(createCheckout((async () => new Response("no", { status: 401 })) as any, env, "ms", null))
})
test("tandatangan webhook: sah, salah rahsia, lama, diubah", () => {
  const raw = '{"a":1}', t = 1_800_000_000, sec = "whsec_test"
  const sig = createHmac("sha256", sec).update(`${t}.${raw}`).digest("hex")
  assert.ok(verifySignature(raw, `t=${t},v1=${sig}`, sec, t + 10))
  assert.ok(!verifySignature(raw, `t=${t},v1=${sig}`, "whsec_lain", t + 10))
  assert.ok(!verifySignature(raw, `t=${t},v1=${sig}`, sec, t + 1000))
  assert.ok(!verifySignature(raw + " ", `t=${t},v1=${sig}`, sec, t + 10))
  assert.ok(!verifySignature(raw, null, sec, t)); assert.ok(!verifySignature(raw, `t=${t},v1=zz`, sec, t))
})
test("fulfil: ambil kunci dari stok, hantar e-mel, rekod tiada e-mel", async () => {
  const st = fakeStore(), mail = mailer()
  await adminAction(st, { action: "stock_add", count: 2 })
  assert.equal(await fulfil(st, mail.fn, env, ev()), "done")
  assert.equal(mail.calls.length, 1)
  const body = JSON.parse(mail.calls[0].init.body)
  assert.deepEqual(body.to, ["a@b.my"]); assert.match(body.text, /PK-[A-Z0-9]{4}(-[A-Z0-9]{4}){3}/)
  assert.match(body.text, /Key anda/); assert.equal(body.reply_to, "pk@pengurus-kampung.com")
  assert.equal(mail.calls[0].init.headers["Idempotency-Key"], "pk-cs_test_AAA111")
  assert.ok(!JSON.stringify([...st.m.values()]).includes("a@b.my"), "e-mel tak boleh disimpan")
  assert.equal((await adminAction(st, { action: "stock" }) as any).body.free, 1)
})
test("fulfil: sesi sama dua kali (completed dan async) hantar sekali sahaja", async () => {
  const st = fakeStore(), mail = mailer()
  await adminAction(st, { action: "stock_add", count: 3 })
  await fulfil(st, mail.fn, env, ev()); await fulfil(st, mail.fn, env, ev("cs_test_AAA111", {}, "checkout.session.async_payment_succeeded"))
  assert.equal(mail.calls.length, 1); assert.equal((await adminAction(st, { action: "stock" }) as any).body.free, 2)
})
test("fulfil: stok kosong jana kunci baharu yang sah dalam stor lesen", async () => {
  const st = fakeStore(), mail = mailer()
  await fulfil(st, mail.fn, env, ev("cs_test_BBB222", { metadata: { lang: "en" } }))
  const key = JSON.parse(mail.calls[0].init.body).text.match(/PK-[A-Z0-9-]+/)[0]
  const { createHash } = await import("node:crypto")
  const rec = st.m.get("r/" + createHash("sha256").update(key).digest("hex"))
  assert.equal(rec.v.status, "active"); assert.match(JSON.parse(mail.calls[0].init.body).subject, /Your Pengurus/)
})
test("fulfil: Resend gagal, cuba semula guna kunci yang sama", async () => {
  const st = fakeStore(), mail = mailer(1)
  await adminAction(st, { action: "stock_add", count: 3 })
  await assert.rejects(fulfil(st, mail.fn, env, ev("cs_test_CCC333")))
  assert.equal((await adminAction(st, { action: "stock" }) as any).body.free, 2)
  await fulfil(st, mail.fn, env, ev("cs_test_CCC333"))
  const k = (c: any) => JSON.parse(c.init.body).text.match(/PK-[A-Z0-9-]+/)[0]
  assert.equal(mail.calls.length, 2); assert.equal(k(mail.calls[0]), k(mail.calls[1]))
  assert.equal((await adminAction(st, { action: "stock" }) as any).body.free, 2)
})
test("fulfil: belum bayar atau acara lain diabaikan, tiada e-mel pembeli dilempar", async () => {
  const st = fakeStore(), mail = mailer()
  assert.equal(await fulfil(st, mail.fn, env, ev("cs_test_D", { payment_status: "unpaid" })), "ignored")
  assert.equal(await fulfil(st, mail.fn, env, ev("cs_test_D", {}, "charge.refunded")), "ignored")
  await assert.rejects(fulfil(st, mail.fn, env, ev("cs_test_E", { customer_details: {} })))
  assert.equal(mail.calls.length, 0)
})
test("e-mel: BM dan EN ada kunci, pautan game, README, 3 peranti, tiada em dash", () => {
  for (const l of ["ms", "en"] as const) { const t = emailContent(l, "PK-AAAA-BBBB-CCCC-DDDD").text
    for (const s of ["PK-AAAA-BBBB-CCCC-DDDD", "pengurus-kampung-full-game.netlify.app/readme/", "3 "]) assert.ok(t.includes(s), l + s)
    assert.ok(!t.includes("—")) }
})

// ---- Refund: matikan kunci ----
const refundEv = (pi = "pi_AAA", over: any = {}) => ({ id: "evt_r", type: "charge.refunded", data: { object: { id: "ch_1", payment_intent: pi, amount: 900, amount_refunded: 900, refunded: true, ...over } } })
async function paid(st: any, pi = "pi_AAA", sid = "cs_test_AAA111") {
  const m = mailer(); await adminAction(st, { action: "stock_add", count: 1 })
  await fulfil(st, m.fn, env, ev(sid, { payment_intent: pi }))
  return JSON.parse(m.calls[0].init.body).text.match(/PK-[A-Z0-9]{4}(-[A-Z0-9]{4}){3}/)[0] as string
}
test("refund penuh: kunci dimatikan, rekod ditanda, ulang tak ralat", async () => {
  const st = fakeStore(), key = await paid(st)
  assert.equal((await adminAction(st, { action: "info", key })).status, 200)
  assert.equal(await fulfil(st, mailer().fn, env, refundEv()), "revoked")
  assert.equal(((await adminAction(st, { action: "info", key })).body as any).status, "revoked")
  assert.equal((st.m.get("o/cs_test_AAA111").v).refunded, true)
  assert.equal(await fulfil(st, mailer().fn, env, refundEv()), "revoked")
})
test("refund separa atau pi tak dikenali: tiada apa-apa dimatikan", async () => {
  const st = fakeStore(), key = await paid(st)
  assert.equal(await fulfil(st, mailer().fn, { ...env, stripeKey: "" }, refundEv("pi_AAA", { refunded: false, amount_refunded: 300 })), "ignored")
  assert.equal(await fulfil(st, mailer().fn, { ...env, stripeKey: "" }, refundEv("pi_LAIN")), "ignored")
  assert.equal(await fulfil(st, mailer().fn, env, refundEv("bukan-pi")), "ignored")
  assert.equal(((await adminAction(st, { action: "info", key })).body as any).status, "active")
})
test("refund: pembelian lama tanpa indeks, cari sesi melalui Stripe", async () => {
  const st = fakeStore(), key = await paid(st, "pi_OLD"); st.m.delete("pi/pi_OLD")
  const calls: string[] = []
  const f = (async (u: string) => { calls.push(u); return Response.json({ data: [{ id: "cs_test_AAA111" }] }) }) as any
  assert.equal(await fulfil(st, f, env, refundEv("pi_OLD")), "revoked")
  assert.match(calls[0], /payment_intent=pi_OLD/)
  assert.equal(((await adminAction(st, { action: "info", key })).body as any).status, "revoked")
})
test("refund: ralat Stripe dilempar supaya Stripe cuba semula", async () => {
  const st = fakeStore(); await paid(st, "pi_OLD"); st.m.delete("pi/pi_OLD")
  await assert.rejects(fulfil(st, (async () => new Response("x", { status: 500 })) as any, env, refundEv("pi_OLD")))
})

test("webhook: jumlah kurang, bukan MYR atau tiada jumlah tak keluarkan kunci; RM9 dan RM15 sah", async () => {
  assert.equal(amountOk({ amount_total: 900, currency: "myr" }), true)
  assert.equal(amountOk({ amount_total: 1500, currency: "MYR" }), true)
  for (const bad of [{ amount_total: 100, currency: "myr" }, { amount_total: 0, currency: "myr" }, { amount_total: 900, currency: "usd" }, { amount_total: "900", currency: "myr" }, { currency: "myr" }, null])
    assert.equal(amountOk(bad), false)
  const st = fakeStore(), mail = mailer()
  assert.equal(await fulfil(st, mail.fn, env, ev("cs_test_LOW", { amount_total: 100 })), "ignored")
  assert.equal(mail.calls.length, 0)
  assert.equal(await fulfil(st, mail.fn, env, ev("cs_test_USD", { currency: "usd" })), "ignored")
  assert.equal(mail.calls.length, 0)
})

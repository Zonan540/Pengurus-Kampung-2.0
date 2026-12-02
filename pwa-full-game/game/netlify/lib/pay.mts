// Bayaran Stripe dan penghantaran kunci. Tiada akses env atau rangkaian terus di sini: semuanya disuntik supaya boleh diuji.
// E-mel pembeli TIDAK disimpan. Stor hanya pegang id sesi Stripe + kunci.
import { createHmac, timingSafeEqual } from "node:crypto"
import { inboxPay, inboxRefund, inboxFail, inboxResolve } from "./inbox.mts"
import { adminAction, type AdminStore } from "./admin.mts"

// Harga pelancaran RM9 sehingga 31 Dis 2026. Harga biasa RM15 bermula 00:00 waktu Malaysia (UTC+8) 1 Jan 2027.
// Harga ditentukan pada saat sesi Stripe dicipta: sesi 23:58 yang dibayar 00:03 kekal RM9.
export const PRICE_LAUNCH_SEN = 900
export const PRICE_REGULAR_SEN = 1500
export const PRICE_SWITCH_MS = Date.parse("2027-01-01T00:00:00+08:00")
export function priceSen(now: number = Date.now()): number { return now >= PRICE_SWITCH_MS ? PRICE_REGULAR_SEN : PRICE_LAUNCH_SEN }
export const PRICE_SEN = PRICE_LAUNCH_SEN // nama lama: harga pelancaran sahaja; guna priceSen(now) untuk caj sebenar
export const GAME_URL = "https://pengurus-kampung-full-game.netlify.app/"
export const README_URL = GAME_URL + "readme/"
export type Fetch = (url: string, init?: RequestInit) => Promise<Response>
export interface Env { stripeKey: string; resendKey: string; siteUrl: string }

// ---- Checkout ----
export function checkoutParams(siteUrl: string, lang: unknown, src: unknown, now: number = Date.now()): URLSearchParams {
  const l = lang === "en" ? "en" : "ms"
  const p = new URLSearchParams()
  p.set("mode", "payment")
  // Kaedah bayaran (FPX, kad) ikut tetapan Payment methods di dashboard Stripe; parameter payment_method_types sudah tidak disokong.
  p.set("line_items[0][quantity]", "1")
  p.set("line_items[0][price_data][currency]", "myr")
  p.set("line_items[0][price_data][unit_amount]", String(priceSen(now)))
  p.set("line_items[0][price_data][product_data][name]", "Pengurus Kampung")
  p.set("success_url", siteUrl + "/terima-kasih/")
  p.set("cancel_url", siteUrl + "/#beli")
  p.set("locale", l === "en" ? "en" : "ms")
  p.set("metadata[lang]", l)
  if (typeof src === "string" && /^[a-z0-9_-]{1,30}$/i.test(src)) p.set("metadata[src]", src)
  return p
}
export async function createCheckout(f: Fetch, env: Env, lang: unknown, src: unknown, now: number = Date.now()): Promise<string> {
  const r = await f("https://api.stripe.com/v1/checkout/sessions", {
    method: "POST",
    headers: { Authorization: "Bearer " + env.stripeKey, "Content-Type": "application/x-www-form-urlencoded" },
    body: checkoutParams(env.siteUrl, lang, src, now).toString(),
  })
  if (!r.ok) {
    let m = ""
    try { const e: any = await r.json(); m = String(e?.error?.type || "") + ": " + String(e?.error?.message || "") } catch {}
    throw new Error("stripe " + r.status + " " + m.slice(0, 200))
  }
  const j: any = await r.json()
  if (typeof j?.url !== "string") throw new Error("stripe no url")
  return j.url
}

// ---- Tandatangan webhook ----
export function verifySignature(raw: string, header: string | null, secret: string, nowSec = Math.floor(Date.now() / 1000), tol = 300): boolean {
  if (!header || !secret) return false
  const parts = Object.fromEntries(header.split(",").map((x) => { const i = x.indexOf("="); return [x.slice(0, i), x.slice(i + 1)] }))
  const t = Number(parts.t); if (!Number.isFinite(t) || Math.abs(nowSec - t) > tol) return false
  const want = createHmac("sha256", secret).update(`${t}.${raw}`).digest()
  return header.split(",").filter((x) => x.startsWith("v1=")).some((x) => {
    const got = Buffer.from(x.slice(3), "hex")
    return got.length === want.length && timingSafeEqual(got, want)
  })
}

// ---- E-mel ----
export function emailContent(lang: "ms" | "en", key: string) {
  if (lang === "en") {
    const subject = "Your Pengurus Kampung key"
    const text = `Thank you for buying Pengurus Kampung.

Your key:
${key}

Play here: ${GAME_URL}
Read me first (with pictures): ${README_URL}

1. Open the game link and enter your key.
2. Tap Install to get a home-screen icon.
3. Your key works on up to 3 devices. Keep this e-mail safe, you will need the key again on a new device.

Game text is in Malay only. Refunds within 7 days: just reply to this e-mail.
Having a problem? Reply to this e-mail.

Zonan, Pengurus Kampung`
    return { subject, text }
  }
  const subject = "Key Pengurus Kampung anda"
  const text = `Terima kasih sebab beli Pengurus Kampung.

Key anda:
${key}

Main di sini: ${GAME_URL}
Baca dulu (bergambar): ${README_URL}

1. Buka pautan game dan isi key anda.
2. Tekan Pasang untuk dapat ikon di skrin.
3. Satu key boleh guna pada 3 peranti. Simpan e-mel ni elok-elok, anda perlukan key bila tukar peranti.

Bayaran balik dalam 7 hari: balas sahaja e-mel ni.
Ada masalah? Balas e-mel ni.

Zonan, Pengurus Kampung`
  return { subject, text }
}
const esc = (s: string) => s.replace(/[&<>]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;" }[c]!))
export async function sendKeyEmail(f: Fetch, env: Env, to: string, lang: "ms" | "en", key: string, sid: string) {
  const { subject, text } = emailContent(lang, key)
  const html = `<div style="font:16px/1.5 system-ui,sans-serif;white-space:pre-wrap">${esc(text).replace(key, `<b style="font:700 20px monospace">${key}</b>`)}</div>`
  const r = await f("https://api.resend.com/emails", {
    method: "POST",
    headers: { Authorization: "Bearer " + env.resendKey, "Content-Type": "application/json", "Idempotency-Key": "pk-" + sid },
    body: JSON.stringify({ from: "Pengurus Kampung <pk@pengurus-kampung.com>", reply_to: "pk@pengurus-kampung.com", to: [to], subject, text, html }),
  })
  if (!r.ok) throw new Error("resend " + r.status)
}

// ---- Penunaian ----
// Idempotent mengikut id sesi Stripe. Lempar ralat bila gagal supaya Stripe cuba semula.
export function amountOk(s: any): boolean {
  return Number.isInteger(s?.amount_total) && s.amount_total >= PRICE_LAUNCH_SEN && String(s?.currency ?? "").toLowerCase() === "myr"
}
export async function fulfil(st: AdminStore, f: Fetch, env: Env, event: any): Promise<"done" | "ignored" | "revoked"> {
  const s = event?.data?.object
  const paid = ["checkout.session.completed", "checkout.session.async_payment_succeeded"].includes(event?.type) && typeof s?.id === "string" && /^cs_[A-Za-z0-9_]+$/.test(s.id) && s.payment_status === "paid"
  const pi = event?.type === "charge.refunded" && typeof s?.payment_intent === "string" && PI_RE.test(s.payment_intent) ? s.payment_intent : null
  if (paid) await inboxPay(st as any, s, event.livemode !== false)
  // Jangan keluarkan kunci kalau jumlah yang dibayar kurang daripada harga pelancaran atau bukan MYR (contohnya sesi lain atau pautan bayaran salah di dashboard Stripe).
  // Hanya semak lantai, bukan jumlah tepat: sesi RM9 yang dibayar selepas 1 Jan 2027 tetap sah. Lantai ini mesti diturunkan kalau harga pelancaran diturunkan.
  if (paid && !amountOk(s)) {
    await inboxFail(st as any, s.id, event.livemode === false, "jumlah " + s.id.slice(-8), new Error("jumlah bayaran tak sepadan: " + String(s.amount_total) + " " + String(s.currency)))
    return "ignored"
  }
  try {
    const r = await fulfilCore(st, f, env, event)
    if (paid && r === "done") await inboxResolve(st as any, s.id)
    if (pi && r === "revoked") await inboxResolve(st as any, pi)
    return r
  } catch (e) {
    if (paid) await inboxFail(st as any, s.id, event.livemode === false, "stripe " + s.id.slice(-8), e)
    else if (pi) await inboxFail(st as any, pi, s?.livemode === false, "refund", e)
    throw e
  }
}
async function fulfilCore(st: AdminStore, f: Fetch, env: Env, event: any): Promise<"done" | "ignored" | "revoked"> {
  if (event?.type === "charge.refunded") return refunded(st, f, env, event)
  if (!["checkout.session.completed", "checkout.session.async_payment_succeeded"].includes(event?.type)) return "ignored"
  const s = event.data?.object
  if (!s || typeof s.id !== "string" || !/^cs_[A-Za-z0-9_]+$/.test(s.id)) return "ignored"
  if (s.payment_status !== "paid") return "ignored"
  const to = s.customer_details?.email ?? s.customer_email
  if (typeof to !== "string" || !to.includes("@")) throw new Error("tiada e-mel pembeli")
  const lang: "ms" | "en" = s.metadata?.lang === "en" ? "en" : "ms"
  const ok = "o/" + s.id
  // Indeks payment_intent -> sesi, supaya refund boleh cari kunci. Awalan pi/ (bukan p/, itu stok kunci).
  if (typeof s.payment_intent === "string" && PI_RE.test(s.payment_intent)) await st.setJSON("pi/" + s.payment_intent, { sid: s.id }, { onlyIfNew: true })

  let cur = await st.getWithMetadata(ok, { type: "json" })
  if (!cur) {
    const made = await st.setJSON(ok, { status: "pending", at: Date.now() }, { onlyIfNew: true })
    cur = await st.getWithMetadata(ok, { type: "json" })
    if (!cur) throw new Error("stor")
    if (!made.modified && cur.data.status === "pending" && Date.now() - cur.data.at < 60000) throw new Error("sedang diproses")
  }
  if (cur.data.emailed) return "done"
  let key: string | undefined = cur.data.key
  if (!key) {
    const label = "stripe " + s.id.slice(-8)
    let r = await adminAction(st, { action: "claim", label })
    if (r.status === 409) r = await adminAction(st, { action: "gen", count: 1, labels: [label] })
    key = r.status === 200 ? (r.body as any).key ?? (r.body as any).keys?.[0]?.key : undefined
    if (!key) throw new Error("gagal dapat kunci")
    const u = await st.setJSON(ok, { status: "keyed", at: Date.now(), key }, { onlyIfMatch: cur.etag })
    if (!u.modified) throw new Error("berlumba, cuba semula")
    cur = await st.getWithMetadata(ok, { type: "json" })
    if (!cur) throw new Error("stor")
  }
  await sendKeyEmail(f, env, to, lang, key, s.id)
  await st.setJSON(ok, { status: "sent", at: Date.now(), key, emailed: true }, { onlyIfMatch: cur.etag })
  return "done"
}

// ---- Refund: matikan kunci ----
// Hanya refund PENUH mematikan kunci (refund separa tak). Kunci yang dimatikan kekal dimatikan, tak masuk balik stok.
// Idempotent: acara sama diterima dua kali tak mengapa. Lempar ralat bila belum boleh diputuskan supaya Stripe cuba semula.
const PI_RE = /^pi_[A-Za-z0-9_]+$/
async function refunded(st: AdminStore, f: Fetch, env: Env, event: any): Promise<"ignored" | "revoked"> {
  const c = event.data?.object
  if (!c || typeof c.payment_intent !== "string" || !PI_RE.test(c.payment_intent)) return "ignored"
  if (!(c.refunded === true || (c.amount > 0 && c.amount_refunded >= c.amount))) return "ignored"
  let sid: string | undefined = (await st.getWithMetadata("pi/" + c.payment_intent, { type: "json" }))?.data?.sid
  if (!sid && env.stripeKey) {
    // pembelian sebelum indeks wujud: tanya Stripe
    const r = await f("https://api.stripe.com/v1/checkout/sessions?limit=1&payment_intent=" + c.payment_intent, { headers: { Authorization: "Bearer " + env.stripeKey } })
    if (!r.ok) throw new Error("stripe cari sesi " + r.status)
    const id = ((await r.json()) as any)?.data?.[0]?.id
    if (typeof id === "string" && /^cs_[A-Za-z0-9_]+$/.test(id)) sid = id
  }
  if (!sid) return "ignored"
  const cur = await st.getWithMetadata("o/" + sid, { type: "json" })
  if (!cur) return "ignored"
  const key: string | undefined = cur.data.key
  if (!key) throw new Error("refund sebelum kunci diberi, cuba semula")
  const r = await adminAction(st, { action: "revoke", key })
  if (r.status !== 200) throw new Error("gagal matikan kunci " + r.status)
  if (!cur.data.refunded) await st.setJSON("o/" + sid, { ...cur.data, refunded: true, refundedAt: Date.now() }, { onlyIfMatch: cur.etag })
  await inboxRefund(st as any, sid, c)
  return "revoked"
}

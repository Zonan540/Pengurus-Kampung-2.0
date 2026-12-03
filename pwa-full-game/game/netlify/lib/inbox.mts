// Inbox admin (keputusan Zonan 29 Nov 2026): bayaran Stripe, refund, penunaian gagal, dan aktivasi pertama kunci itch.
// Awalan n/ dalam stor lesen. TIADA e-mel pembeli disimpan (ikut halaman Privasi). Semua penulisan best-effort:
// ia tak pernah melempar ralat, jadi webhook Stripe dan aktivasi itch tak terjejas kalau Inbox gagal.
export interface InboxStore {
  getWithMetadata(k: string, o: { type: "json" }): Promise<{ data: any; etag: string } | null>
  setJSON(k: string, v: unknown, o?: { onlyIfNew?: boolean; onlyIfMatch?: string }): Promise<{ modified: boolean }>
  list(o: { prefix: string }): Promise<{ blobs: { key: string }[] }>
  delete?(k: string): Promise<void>
}
export type Kind = "pay" | "refund" | "fail" | "itch"
export interface Entry { id: string; t: Kind; at: number; read: boolean; amt?: number | null; cur?: string; label?: string; test?: boolean; why?: string; st?: "open" | "done" | "auto"; old?: boolean; item?: string }
export const KEEP_MS = 90 * 864e5, SHOW = 100
const IMPORT_MARK = "x/inbox-import"
// 2 Dis 2026: deploy README menimpa kod Inbox, jadi peristiwa selepas masa ini tak direkod. Diisi semula sekali sahaja.
export const GAP_FROM = Date.UTC(2026, 11, 2, 4, 55, 0)
const GAP_MARK = "x/inbox-isi-semula-2dis"
const safeWhy = (e: unknown) => String((e as Error)?.message ?? e ?? "ralat").replace(/\S+@\S+/g, "…").slice(0, 80)

async function put(st: Pick<InboxStore, "setJSON">, key: string, e: Omit<Entry, "id">) {
  try { await st.setJSON(key, e, { onlyIfNew: true }) } catch { /* Inbox tak patut ganggu bayaran */ }
}
// Bayaran diterima (idempotent mengikut sesi).
export const inboxPay = (st: InboxStore, s: any, livemode: boolean) =>
  put(st, "n/pay:" + s.id, { t: "pay", at: Date.now(), read: false, amt: Number.isInteger(s.amount_total) ? s.amount_total : null, cur: typeof s.currency === "string" ? s.currency.toLowerCase().slice(0, 3) : "myr", label: "stripe " + String(s.id).slice(-8), test: !livemode })
export const inboxRefund = (st: InboxStore, sid: string, c: any) =>
  put(st, "n/ref:" + sid, { t: "refund", at: Date.now(), read: false, amt: Number.isInteger(c?.amount_refunded) ? c.amount_refunded : null, cur: typeof c?.currency === "string" ? c.currency.toLowerCase().slice(0, 3) : "myr", label: "stripe " + sid.slice(-8), test: c?.livemode === false })
export const inboxItch = (st: Pick<InboxStore, "setJSON">, id: string) => put(st, "n/itch:" + id, { t: "itch", at: Date.now(), read: false, item: id })
// Kegagalan: kekal terbuka sehingga selesai sendiri atau Zonan tekan Selesai.
export async function inboxFail(st: InboxStore, ref: string, test: boolean, label: string, err: unknown) {
  try {
    const k = "n/fail:" + ref, cur = await st.getWithMetadata(k, { type: "json" })
    if (cur) { if (cur.data.st === "open") await st.setJSON(k, { ...cur.data, why: safeWhy(err) }, { onlyIfMatch: cur.etag }); return }
    await st.setJSON(k, { t: "fail", at: Date.now(), read: false, st: "open", why: safeWhy(err), label, test }, { onlyIfNew: true })
  } catch { /* abaikan */ }
}
export async function inboxResolve(st: InboxStore, ref: string) {
  try {
    const k = "n/fail:" + ref, cur = await st.getWithMetadata(k, { type: "json" })
    if (cur && cur.data.st === "open") await st.setJSON(k, { ...cur.data, st: "auto", read: true }, { onlyIfMatch: cur.etag })
  } catch { /* abaikan */ }
}

// Import sekali sahaja: jualan Stripe sedia ada (rekod o/) dan aktivasi itch sejak `since`, ditanda sudah dibaca.
export async function inboxImport(st: InboxStore, since: number, force = false, unreadFrom = Infinity): Promise<{ imported: number; already?: boolean }> {
  if (!(await st.setJSON(IMPORT_MARK, { at: Date.now() }, { onlyIfNew: true })).modified && !force) return { imported: 0, already: true }
  let n = 0
  for (const b of (await st.list({ prefix: "o/" })).blobs) {
    const c = await st.getWithMetadata(b.key, { type: "json" }); if (!c || !c.data.key) continue
    const sid = b.key.slice(2), at = Number(c.data.at) || Date.now()
    if ((await st.setJSON("n/pay:" + sid, { t: "pay", at, read: at < unreadFrom, amt: null, cur: "myr", label: "stripe " + sid.slice(-8), test: false, old: at < unreadFrom }, { onlyIfNew: true })).modified) n++
    const rat = Number(c.data.refundedAt) || at
    if (c.data.refunded && (await st.setJSON("n/ref:" + sid, { t: "refund", at: rat, read: rat < unreadFrom, amt: null, cur: "myr", label: "stripe " + sid.slice(-8), test: false, old: rat < unreadFrom }, { onlyIfNew: true })).modified) n++
  }
  for (const b of (await st.list({ prefix: "r/" })).blobs) {
    const c = await st.getWithMetadata(b.key, { type: "json" }); if (!c || c.data.src !== "itch" || !(c.data.devices ?? []).length) continue
    const first = Math.min(...c.data.devices.map((d: any) => Number(d.at))); if (first < since) continue
    const id = b.key.slice(2, 14)
    if ((await st.setJSON("n/itch:" + id, { t: "itch", at: first, read: first < unreadFrom, item: id, old: first < unreadFrom }, { onlyIfNew: true })).modified) n++
  }
  return { imported: n }
}

// Isi semula tempoh tertimpa: yang berlaku sejak GAP_FROM ditanda belum dibaca. Penanda ditulis selepas siap
// (kalau gagal separuh jalan, cuba lagi; onlyIfNew elak pendua).
export async function inboxBackfill(st: InboxStore, since: number): Promise<number> {
  if (await st.getWithMetadata(GAP_MARK, { type: "json" })) return 0
  const r = await inboxImport(st, since, true, GAP_FROM)
  await st.setJSON(GAP_MARK, { at: Date.now(), n: r.imported }, { onlyIfNew: true })
  return r.imported
}

// Senarai (terkini dahulu, 90 hari, 100 paparan). testIds = kunci itch yang Zonan tanda Ujian: tak dipapar.
export async function inboxList(st: InboxStore, testIds: string[], now = Date.now()) {
  const out: Entry[] = []
  for (const b of (await st.list({ prefix: "n/" })).blobs) {
    const c = await st.getWithMetadata(b.key, { type: "json" }); if (!c) continue
    const e: Entry = { ...c.data, id: b.key.slice(2) }
    if (e.t === "itch" && e.item && testIds.includes(e.item)) continue
    if (now - e.at > KEEP_MS && e.st !== "open") { try { await st.delete?.(b.key) } catch { /* abaikan */ } continue }
    out.push(e)
  }
  out.sort((a, c) => c.at - a.at)
  const open = out.filter((e) => e.t === "fail" && e.st === "open" && !e.test).length
  const unread = out.filter((e) => !e.read && !e.test).length
  const fails = out.filter((e) => e.t === "fail" && e.st === "open"), rest = out.filter((e) => !(e.t === "fail" && e.st === "open"))
  return { unread, open, entries: [...fails, ...rest].slice(0, SHOW) }
}
export async function inboxMark(st: InboxStore, b: { id?: unknown; all?: unknown; done?: unknown }): Promise<number> {
  const ids: string[] = b.all === true ? (await st.list({ prefix: "n/" })).blobs.map((x) => x.key.slice(2)) : typeof b.id === "string" ? [b.id] : []
  let n = 0
  for (const id of ids) {
    if (!/^(pay|ref|fail|itch):[A-Za-z0-9_]+$/.test(id)) continue
    for (let i = 0; i < 4; i++) {
      const cur = await st.getWithMetadata("n/" + id, { type: "json" }); if (!cur) break
      const d = cur.data
      const next = b.done === true ? (d.t === "fail" ? { ...d, st: "done", read: true } : d) : { ...d, read: true }
      if (JSON.stringify(next) === JSON.stringify(d)) break
      if ((await st.setJSON("n/" + id, next, { onlyIfMatch: cur.etag })).modified) { n++; break }
    }
  }
  return n
}

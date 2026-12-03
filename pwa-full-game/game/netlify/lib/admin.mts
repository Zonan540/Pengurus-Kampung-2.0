// Tindakan admin atas stor lesen. Auth dibuat oleh fungsi; di sini hanya logik.
import { createHash } from "node:crypto"
import { newLicenseKey, parseKey, type Store } from "./lic.mts"
import { readStats, readVisits, dayOf } from "./stats.mts"
import { inboxList, inboxMark, inboxImport, inboxBackfill } from "./inbox.mts"

export interface AdminStore extends Store { list(o: { prefix: string }): Promise<{ blobs: { key: string }[] }> }
const sha = (s: string) => createHash("sha256").update(s).digest("hex")
export const MAX_GEN = 100
// Kunci diaktifkan sebenar (keputusan Zonan 24 Nov 2026): kunci itch dan WhatsApp dikira bersama, hanya yang pernah diaktifkan
// pada sekurang-kurangnya satu peranti, aktivasi pertama pada atau selepas 22 Nov 2026 00:00 waktu Malaysia, bukan revoked,
// dan label bukan ujian. Tambah label ujian lain (huruf kecil, padanan penuh) dalam EXCLUDE_LABELS.
export const ACTIVE_SINCE = Date.UTC(2026, 10, 21, 16, 0, 0)
export const EXCLUDE_LABELS: string[] = []
// DIKONGSI (keputusan Zonan 29 Nov 2026): hanya kunci yang sudah sampai kepada pembeli muncul dalam dashboard admin.
// Kunci itch (pembeli itch), atau kunci yang ada label pembeli (stok yang diambil, atau dijana dengan label).
// Stok belum diambil dan kunci tanpa label bukan kunci dikongsi: tak dikira dan tak dipaparkan, walaupun ada yang mengaktifkannya.
export const isShared = (r: any): boolean => r.src === "itch" || String(r.label ?? "").trim() !== ""
// Sebab sesuatu rekod TIDAK dikira (null = dikira). Rekod tanpa peranti tak pernah dikira.
export function whyNot(r: any, since = ACTIVE_SINCE, exclude = EXCLUDE_LABELS, ids: string[] = []): string | null {
  const ds: any[] = r.devices ?? []; if (!ds.length) return "belum diaktifkan"
  if (!isShared(r)) return "belum dikongsi"
  if (r.status !== "active") return "dimatikan (revoked)"
  const label = String(r.label ?? "").trim().toLowerCase()
  if (ids.includes(r.id)) return "ditanda ujian"
  if (label.startsWith("ujian") || exclude.includes(label)) return "label ujian"
  if (Math.min(...ds.map((d) => Number(d.at))) < since) return "aktif pertama sebelum 22 Nov"
  return null
}
export function countActivated(records: any[], since = ACTIVE_SINCE, exclude = EXCLUDE_LABELS, ids: string[] = []): number {
  return records.filter((r) => whyNot(r, since, exclude, ids) === null).length
}
// Kunci TERJUAL (keputusan Zonan 26 Nov 2026): kunci yang sampai kepada pembeli, bukan kunci yang dijana.
// - WhatsApp/TikTok: kunci stok yang diambil dengan label pembeli (claim), atau dijana dengan label.
// - Stripe: label bermula "stripe " (webhook mengambil dari stok dengan label itu). Refund penuh mematikan kunci, jadi tak dikira.
// - Itch: server tak nampak jualan itch; hanya dikira bila kunci diaktifkan (aktivasi pertama pada/selepas ACTIVE_SINCE).
// Dibuang: revoked, ditanda ujian, label bermula "ujian". Kunci dijana tanpa label (stok belum diambil) bukan jualan.
export type Channel = "stripe" | "wa" | "itch"
export function soldChannel(r: any, since = ACTIVE_SINCE, ids: string[] = []): Channel | null {
  if (r.status !== "active" || ids.includes(r.id)) return null
  const label = String(r.label ?? "").trim().toLowerCase()
  if (label.startsWith("ujian")) return null
  if (r.src === "itch") {
    const ds: any[] = r.devices ?? []
    return ds.length && Math.min(...ds.map((d) => Number(d.at))) >= since ? "itch" : null
  }
  if (!label) return null
  return label.startsWith("stripe ") ? "stripe" : "wa"
}
export function soldSummary(records: any[], since = ACTIVE_SINCE, ids: string[] = []) {
  const out = { total: 0, stripe: 0, wa: 0, itch: 0, days: {} as Record<string, number> }
  for (const r of records) {
    const c = soldChannel(r, since, ids); if (!c) continue
    out.total++; out[c]++
    const at = c === "itch" ? Math.min(...r.devices.map((d: any) => Number(d.at))) : Number(r.soldAt ?? r.created)
    const d = dayOf(at); out.days[d] = (out.days[d] ?? 0) + 1
  }
  return out
}
// Rekod yang Zonan tanda sebagai ujian (id sahaja, tiada kunci). Disimpan dalam stor yang sama, awalan x/.
const TESTKEY = "x/ujian"
async function testIds(st: AdminStore): Promise<string[]> { return (await st.getWithMetadata(TESTKEY, { type: "json" }))?.data?.ids ?? [] }
const pid = (key: string) => sha(key).slice(0, 12)
// Stok kunci pra-jana: rekod p/<id> dalam stor yang sama (awalan berasingan dari lesen r/<hash>). Teks kunci hanya di sini.
async function poolEntries(st: AdminStore) {
  const out: { k: string; etag?: string; d: any }[] = []
  for (const b of (await st.list({ prefix: "p/" })).blobs) { const c = await st.getWithMetadata(b.key, { type: "json" }); if (c) out.push({ k: b.key, etag: c.etag, d: c.data }) }
  return out
}
async function newKeyRecord(st: AdminStore, extra: object = {}) {
  for (let t = 0; t < 5; t++) {
    const key = newLicenseKey(), k = "r/" + sha(key)
    if ((await st.setJSON(k, { src: "wa", status: "active", created: Date.now(), label: null, devices: [], ...extra }, { onlyIfNew: true })).modified) return { key, id: k.slice(2, 14) }
  }
  return null
}

// Cari rekod melalui kunci penuh atau id (12+ aksara hex pertama hash). Pulangkan kunci stor atau null.
async function resolve(st: AdminStore, t: { key?: unknown; id?: unknown }): Promise<string | null> {
  if (t.key !== undefined) { const p = parseKey(t.key); return p ? "r/" + sha(p.key) : null }
  if (typeof t.id === "string" && /^[0-9a-f]{12,64}$/.test(t.id)) {
    const hit = (await st.list({ prefix: "r/" + t.id })).blobs
    return hit.length === 1 ? hit[0].key : null
  }
  return null
}
async function mutate(st: AdminStore, k: string, fn: (r: any) => any) {
  for (let i = 0; i < 4; i++) {
    const cur = await st.getWithMetadata(k, { type: "json" }); if (!cur) return null
    const next = fn(structuredClone(cur.data))
    if ((await st.setJSON(k, next, { onlyIfMatch: cur.etag })).modified) return next
  }
  throw new Error("busy")
}
const view = (k: string, r: any) => ({ id: k.slice(2, 14), src: r.src, status: r.status, label: r.label ?? null, created: r.created,
  devices: r.devices.map((d: any) => ({ at: d.at, dev: String(d.id).slice(0, 6) })) })

async function allRecords(st: AdminStore) {
  const ks = (await st.list({ prefix: "r/" })).blobs.map((x) => x.key), out: any[] = []
  const pool = new Map((await poolEntries(st)).filter((e) => e.d.label).map((e) => [e.k.slice(2), e.d]))
  for (const k of ks) { const c = await st.getWithMetadata(k, { type: "json" }); if (c) { const v: any = view(k, c.data), pe = pool.get(v.id); if (!v.label) v.label = pe?.label ?? null; v.soldAt = pe?.sentAt ?? v.created; out.push(v) } }
  out.sort((a, c) => c.created - a.created); return out
}

export async function adminAction(st: AdminStore, b: any): Promise<{ status: number; body: unknown }> {
  const bad = (m: string, status = 400) => ({ status, body: { error: m } })
  switch (b?.action) {
    case "gen": {
      const n = Number(b.count)
      if (!Number.isInteger(n) || n < 1 || n > MAX_GEN) return bad("count 1-" + MAX_GEN)
      const labels: unknown[] = Array.isArray(b.labels) ? b.labels : []
      const keys: { key: string; id: string }[] = []
      for (let i = 0; i < n; i++) {
        const label = typeof labels[i] === "string" ? String(labels[i]).slice(0, 60) : null
        for (let t = 0; t < 5; t++) {
          const key = newLicenseKey(), k = "r/" + sha(key)
          if ((await st.setJSON(k, { src: "wa", status: "active", created: Date.now(), label, devices: [] }, { onlyIfNew: true })).modified) { keys.push({ key, id: k.slice(2, 14) }); break }
        }
      }
      return keys.length === n ? { status: 200, body: { keys } } : bad("gagal jana sebahagian", 500)
    }
    case "revoke": case "unrevoke": case "reset": {
      const k = await resolve(st, b); if (!k) return bad("kunci atau id tak dijumpai", 404)
      // kunci itch yang belum pernah diaktifkan: matikan awal supaya tak boleh diaktifkan kemudian
      if (b.action === "revoke" && !(await st.getWithMetadata(k, { type: "json" })) && parseKey(b.key)?.kind === "itch")
        await st.setJSON(k, { src: "itch", status: "revoked", created: Date.now(), revokedAt: Date.now(), devices: [] }, { onlyIfNew: true })
      // revokedAt: cap masa pembatalan, untuk pemadaman data awan selepas 30 hari (cloud.mts purgeRevoked). unrevoke memadamnya.
      const r = await mutate(st, k, (x) => b.action === "reset" ? { ...x, devices: [] }
        : b.action === "revoke" ? { ...x, status: "revoked", revokedAt: x.revokedAt ?? Date.now() }
        : { ...x, status: "active", revokedAt: undefined, cloudPurged: undefined })
      return r ? { status: 200, body: view(k, r) } : bad("tak dijumpai", 404)
    }
    case "info": {
      const k = await resolve(st, b); if (!k) return bad("kunci atau id tak dijumpai", 404)
      const c = await st.getWithMetadata(k, { type: "json" }); return c ? { status: 200, body: view(k, c.data) } : bad("tak dijumpai", 404)
    }
    case "stock_add": {
      const n = Number(b.count)
      if (!Number.isInteger(n) || n < 1 || n > MAX_GEN) return bad("count 1-" + MAX_GEN)
      let made = 0
      for (let i = 0; i < n; i++) {
        const r = await newKeyRecord(st); if (!r) break
        if ((await st.setJSON("p/" + r.id, { key: r.key, status: "free", created: Date.now() }, { onlyIfNew: true })).modified) made++
      }
      return made === n ? { status: 200, body: { added: made } } : bad("gagal jana sebahagian", 500)
    }
    case "claim": {
      const label = typeof b.label === "string" ? b.label.trim().slice(0, 60) : ""
      if (!label) return bad("label diperlukan")
      const free = (await poolEntries(st)).filter((e) => e.d.status === "free").sort((a, c) => a.d.created - c.d.created || (a.k < c.k ? -1 : 1))
      for (const e of free) {
        if ((await st.setJSON(e.k, { ...e.d, status: "sent", label, sentAt: Date.now() }, { onlyIfMatch: e.etag })).modified)
          return { status: 200, body: { key: e.d.key, id: e.k.slice(2), left: free.length - 1 } }
      }
      return bad("stok habis", 409)
    }
    case "stock": {
      const es = await poolEntries(st)
      const sent = es.filter((e) => e.d.status === "sent").sort((a, c) => c.d.sentAt - a.d.sentAt).slice(0, 300)
        .map((e) => ({ id: e.k.slice(2), key: e.d.key, label: e.d.label, sentAt: e.d.sentAt }))
      return { status: 200, body: { free: es.filter((e) => e.d.status === "free").length, sent } }
    }
    case "unclaim": {
      if (typeof b.id !== "string" || !/^[0-9a-f]{12}$/.test(b.id)) return bad("id tak sah", 404)
      const pk = "p/" + b.id, e = await st.getWithMetadata(pk, { type: "json" })
      if (!e || e.data.status !== "sent") return bad("bukan kunci dihantar", 404)
      const l = await st.getWithMetadata("r/" + sha(e.data.key), { type: "json" })
      if (l && l.data.devices.length > 0) return bad("kunci sudah diaktifkan, tak boleh dipulangkan", 409)
      const r = await st.setJSON(pk, { key: e.data.key, status: "free", created: e.data.created }, { onlyIfMatch: e.etag })
      return r.modified ? { status: 200, body: { ok: true } } : bad("cuba lagi", 409)
    }
    case "list": {
      const out = (await allRecords(st)).filter(isShared)
      return { status: 200, body: { count: out.length, records: out } }
    }
    case "stats": {
      const a = await readStats(st), recs = await allRecords(st), ids = await testIds(st)
      // licenses = kunci diaktifkan sebenar; licensesAll = kunci dikongsi (stok belum diambil tak dikira); sold = kunci terjual
      return { status: 200, body: { ...a, licenses: countActivated(recs, ACTIVE_SINCE, EXCLUDE_LABELS, ids), licensesAll: recs.filter(isShared).length,
        sold: soldSummary(recs, ACTIVE_SINCE, ids), visits: await readVisits(st) } }
    }
    case "activated": {
      const ids = await testIds(st), recs = await allRecords(st)
      const rows = recs.filter((r) => r.devices.length && isShared(r)).map((r) => ({ id: r.id, src: r.src, status: r.status, label: r.label, devices: r.devices.length,
        first: Math.min(...r.devices.map((d: any) => Number(d.at))), why: whyNot(r, ACTIVE_SINCE, EXCLUDE_LABELS, ids) })).sort((x, y) => x.first - y.first)
      return { status: 200, body: { since: ACTIVE_SINCE, hidden: recs.filter((r) => r.devices.length && !isShared(r)).length, counted: rows.filter((r) => !r.why).length, rows } }
    }
    case "mark_test": {
      if (typeof b.id !== "string" || !/^[0-9a-f]{12}$/.test(b.id) || typeof b.on !== "boolean") return bad("id atau on tak sah")
      if (!(await st.list({ prefix: "r/" + b.id })).blobs.length) return bad("rekod tak dijumpai", 404)
      for (let i = 0; i < 4; i++) {
        const cur = await st.getWithMetadata(TESTKEY, { type: "json" }), ids: string[] = cur?.data?.ids ?? []
        const next = b.on ? [...new Set([...ids, b.id])] : ids.filter((x) => x !== b.id)
        if ((await st.setJSON(TESTKEY, { ids: next }, cur ? { onlyIfMatch: cur.etag } : { onlyIfNew: true })).modified) return { status: 200, body: { ok: true, ids: next.length } }
      }
      return bad("cuba lagi", 409)
    }
    case "inbox": {
      await inboxBackfill(st as any, ACTIVE_SINCE).catch(() => null)   // tempoh tertimpa 2-3 Dis, mesti sebelum import biasa
      await inboxImport(st as any, ACTIVE_SINCE).catch(() => null)   // sekali sahaja (penanda x/inbox-import)
      return { status: 200, body: await inboxList(st as any, await testIds(st)) }
    }
    case "inbox_read": return { status: 200, body: { n: await inboxMark(st as any, { id: b.id, all: b.all === true }) } }
    case "inbox_done": return { status: 200, body: { n: await inboxMark(st as any, { id: b.id, done: true }) } }
    default: return bad("action tak dikenali")
  }
}

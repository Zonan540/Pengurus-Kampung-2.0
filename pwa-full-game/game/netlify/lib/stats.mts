// Statistik anonim (2.12). Tiada nama, kunci, ID peranti atau IP disimpan. Hanya kiraan agregat.
// "Pemain aktif" dikira daripada token harian (hash peranti+hari) yang berubah setiap hari, jadi tak boleh dikaitkan antara hari.
import type { Store } from "./lic.mts"

export const STATES = ["Johor", "Kedah", "Kelantan", "Terengganu", "Pahang", "Perak", "Selangor", "Negeri Sembilan", "Melaka", "Pulau Pinang", "Sabah", "Perlis", "Sarawak"] as const
export const OTHER = "Lain-lain"
export type StatStore = Store & { delete?(k: string): Promise<void> }
export type Season = { t: "season"; st: string; m: number; w: number; d: number; l: number; gf: number; ga: number; min: number; up: number; dn: number; ch: number; cup: number; via: "pwa" | "zip" }
export type Open = { t: "open"; tok: string; via: "pwa" | "zip" }
export type Demo = { t: "demo" }
// Lawatan laman landing (pengurus-kampung.com). Token rawak per sesi tab (sessionStorage), bukan ID peranti: dikira sebagai "lawatan", bukan pelawat unik.
export const VISIT_SRC = ["tiktok", "threads", "youtube", "instagram", "facebook", "kad", "whatsapp", "terus"] as const
export const VISIT_OTHER = "lain"
export type Visit = { t: "visit"; tok: string; src: string; ev: "view" | "buy" }
const SUM = ["m", "w", "d", "l", "gf", "ga", "min", "up", "dn", "ch", "cup"] as const
const MAXV: Record<(typeof SUM)[number], number> = { m: 120, w: 120, d: 120, l: 120, gf: 400, ga: 400, min: 14400, up: 1, dn: 1, ch: 1, cup: 3 }
const DAYS_KEEP = 120

export const dayOf = (ms = Date.now()) => new Date(ms + 8 * 3600e3).toISOString().slice(0, 10) // hari Malaysia (UTC+8)
const int = (v: unknown, max: number) => (typeof v === "number" && Number.isInteger(v) && v >= 0 && v <= max ? v : null)

export function parseStat(b: any): Season | Open | Demo | Visit | null {
  if (!b || typeof b !== "object") return null
  if (b.t === "visit") {
    if (typeof b.tok !== "string" || !/^[0-9a-f]{16,64}$/.test(b.tok) || (b.ev !== "view" && b.ev !== "buy")) return null
    const raw = typeof b.src === "string" ? b.src.trim().toLowerCase() : ""
    const src = !raw ? "terus" : (VISIT_SRC as readonly string[]).includes(raw) ? raw : VISIT_OTHER // sumber tak dikenali digabung: tiada teks bebas disimpan
    return { t: "visit", tok: b.tok, src, ev: b.ev }
  }
  if (b.t === "demo") return { t: "demo" } // isyarat demo tamat: tiada medan lain diterima
  const via = b.via === "zip" ? "zip" : "pwa"
  if (b.t === "open") return typeof b.tok === "string" && /^[0-9a-f]{16,64}$/.test(b.tok) ? { t: "open", tok: b.tok, via } : null
  if (b.t !== "season") return null
  const o: any = { t: "season", via, st: (STATES as readonly string[]).includes(b.st) ? b.st : OTHER }
  for (const k of SUM) { const v = int(b[k], MAXV[k]); if (v === null) return null; o[k] = v }
  if (o.w + o.d + o.l !== o.m || o.m < 1) return null
  if (o.min > o.m * 120 || o.min < o.m * 90) return null
  return o
}
const blank = () => Object.fromEntries(SUM.map((k) => [k, 0])) as Record<(typeof SUM)[number], number>
const empty = () => ({ v: 1, seasons: 0, ...blank(), via: { pwa: 0, zip: 0 }, byState: {} as Record<string, any>, demo: 0, days: {} as Record<string, { open: number; seasons: number; demo?: number }>, maxOpen: { n: 0, day: "" }, first: dayOf() })

async function update(st: StatStore, k: string, fn: (cur: any | null) => any | null) {
  for (let i = 0; i < 14; i++) {
    if (i) await new Promise((r) => setTimeout(r, Math.random() * 15 * i))
    const cur = await st.getWithMetadata(k, { type: "json" })
    const next = fn(cur ? structuredClone(cur.data) : null); if (next === null) return false
    const r = cur ? await st.setJSON(k, next, { onlyIfMatch: cur.etag }) : await st.setJSON(k, next, { onlyIfNew: true })
    if (r.modified) return true
  }
  throw new Error("busy")
}
function prune(a: any, today: string) {
  const keep = Object.keys(a.days).sort().slice(-DAYS_KEEP); for (const d of Object.keys(a.days)) if (!keep.includes(d)) delete a.days[d]
  void today
}
export async function recordStat(st: StatStore, p: Season | Open | Demo | Visit, now = Date.now()): Promise<boolean> {
  const day = dayOf(now)
  if (p.t === "visit") return recordVisit(st, p, now)
  if (p.t === "demo") {
    await update(st, "s/agg", (c) => {
      const a = c ?? empty(); a.demo = (a.demo ?? 0) + 1
      const d = (a.days[day] ??= { open: 0, seasons: 0 }); d.demo = (d.demo ?? 0) + 1
      prune(a, day); return a
    })
    return true
  }
  if (p.t === "open") {
    let fresh = false
    await update(st, "s/t/" + day, (c) => { const toks: string[] = c?.toks ?? []; if (toks.includes(p.tok) || toks.length >= 20000) return null; fresh = true; return { toks: [...toks, p.tok] } })
    if (!fresh) return false
    await update(st, "s/agg", (c) => {
      const a = c ?? empty(); const d = (a.days[day] ??= { open: 0, seasons: 0 }); d.open++; a.via[p.via]++
      if (d.open > a.maxOpen.n) a.maxOpen = { n: d.open, day }
      prune(a, day); return a
    })
    // buang senarai token lama (privasi): hanya hari ini dan semalam disimpan
    if (st.delete) for (const old of [dayOf(now - 2 * 864e5), dayOf(now - 3 * 864e5)]) { try { await st.delete("s/t/" + old) } catch { /* abaikan */ } }
    return true
  }
  await update(st, "s/agg", (c) => {
    const a = c ?? empty(); a.seasons++; a.via[p.via]++
    const s = (a.byState[p.st] ??= { seasons: 0, ...blank() }); s.seasons++
    for (const k of SUM) { a[k] += p[k]; s[k] += p[k] }
    const d = (a.days[day] ??= { open: 0, seasons: 0 }); d.seasons++
    prune(a, day); return a
  })
  return true
}
export async function readStats(st: Store & { list(o: { prefix: string }): Promise<{ blobs: { key: string }[] }> }) {
  const c = await st.getWithMetadata("s/agg", { type: "json" })
  const lic = (await st.list({ prefix: "r/" })).blobs.length
  const a = c ? c.data : empty()
  return { ...a, licenses: lic, today: dayOf() }
}

// ---- Lawatan landing page ----
// Agregat dalam kunci berasingan "v/agg" (elak perebutan dengan s/agg): days[hari][sumber] = { v: lawatan, b: klik Beli }.
// Token sesi hanya disimpan hari ini dan semalam untuk menolak kiraan berganda; lepas itu dibuang.
const emptyVisits = () => ({ v: 1, first: dayOf(), days: {} as Record<string, Record<string, { v: number; b: number }>> })
export async function recordVisit(st: StatStore, p: Visit, now = Date.now()): Promise<boolean> {
  const day = dayOf(now), entry = p.tok + ":" + p.ev
  let fresh = false
  await update(st, "v/t/" + day, (c) => { const e: string[] = c?.e ?? []; if (e.includes(entry) || e.length >= 40000) return null; fresh = true; return { e: [...e, entry] } })
  if (!fresh) return false
  await update(st, "v/agg", (c) => {
    const a = c ?? emptyVisits(); const d = ((a.days[day] ??= {})[p.src] ??= { v: 0, b: 0 })
    if (p.ev === "view") d.v++; else d.b++
    const keep = Object.keys(a.days).sort().slice(-DAYS_KEEP); for (const k of Object.keys(a.days)) if (!keep.includes(k)) delete a.days[k]
    return a
  })
  if (st.delete) for (const old of [dayOf(now - 2 * 864e5), dayOf(now - 3 * 864e5)]) { try { await st.delete("v/t/" + old) } catch { /* abaikan */ } }
  return true
}
export async function readVisits(st: Store) {
  const c = await st.getWithMetadata("v/agg", { type: "json" })
  return c ? c.data : emptyVisits()
}

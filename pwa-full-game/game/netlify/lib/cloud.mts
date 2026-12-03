// Simpanan awan 3.0. Logik tulen: stor dan jam disuntik supaya boleh diuji tanpa rangkaian.
// Susun atur kunci dalam stor "licenses" (awalan c/ berasingan daripada lesen r/ dan stok p/):
//   c/<sha256(kunci)>/m        meta: careerId, rev, schema, versions[], tulis terakhir (untuk had kadar)
//   c/<sha256(kunci)>/d/<rev>.<n>  data gzip dalam base64 (n = nombor rawak setiap percubaan tulis, supaya dua peranti yang berlumba
//                                  tak boleh menimpa data satu sama lain; hanya yang menang meta dirujuk)
// Awan simpan versi semasa + 3 versi sebelumnya. Hanya hash kunci dalam laluan, teks kunci tak disimpan.
import { createHash, randomBytes } from "node:crypto"
import { check, parseKey, type Store } from "./lic.mts"

export interface CloudStore extends Store {
  list(o: { prefix: string }): Promise<{ blobs: { key: string }[] }>
  delete(key: string): Promise<void>
}

export const MAX_BYTES = 4 * 1024 * 1024        // had 4 MB termampat (gzip); base64 ~5.6 juta bait, bawah had 6 MB Netlify Functions
export const KEEP_OLD = 3                       // versi sebelumnya yang disimpan, selain yang semasa
export const MIN_GAP_MS = 60_000                // 1 tulisan setiap 60 saat setiap kunci
export const MAX_PER_DAY = 100                  // 100 tulisan sehari setiap kunci (hari = UTC+8)
export const PURGE_AFTER_MS = 30 * 24 * 3600 * 1000

const sha = (s: string) => createHash("sha256").update(s).digest("hex")
const base = (key: string) => "c/" + sha(key)
const mk = (key: string) => base(key) + "/m"
const dk = (key: string, rev: number, n: string) => base(key) + "/d/" + rev + "." + n
const dayOf = (t: number) => new Date(t + 8 * 3600 * 1000).toISOString().slice(0, 10)

export type Version = { rev: number; n: string; schema: number; club: string; season: number; at: number; bytes: number }
type Meta = { careerId: string; rev: number; schema: number; versions: Version[]; lastWrite: number; day: string; dayCount: number }
export type Out = { status: number; body: any }
const bad = (status: number, error: string, extra: object = {}): Out => ({ status, body: { error, ...extra } })

const pubVersion = (v: Version) => ({ rev: v.rev, schema: v.schema, club: v.club, season: v.season, at: v.at, bytes: v.bytes })
const pubMeta = (m: Meta) => ({ exists: true, careerId: m.careerId, rev: m.rev, schema: m.schema, current: pubVersion(m.versions[0]), versions: m.versions.slice(1).map(pubVersion) })

const validId = (s: unknown): s is string => typeof s === "string" && /^[A-Za-z0-9-]{8,64}$/.test(s)
const posInt = (n: unknown): n is number => typeof n === "number" && Number.isInteger(n) && n >= 0 && n < 1e9
const cleanClub = (s: unknown) => (typeof s === "string" ? s.slice(0, 60) : "")

// Sahkan lesen dahulu. Kunci dibatalkan = akses awan mati serta-merta (Zonan, 29 Nov 2026).
async function auth(st: CloudStore, b: any): Promise<{ key: string } | Out> {
  const r: any = await check(st, b?.key, b?.deviceId, b?.token)
  if (r.error) return bad(400, "format")
  if (r.status === "revoked") return bad(403, "revoked")
  if (r.status !== "ok") return bad(401, "unknown")
  return { key: parseKey(b.key)!.key }
}

export async function cloudAction(st: CloudStore, b: any, now = Date.now()): Promise<Out> {
  const a = await auth(st, b)
  if ("status" in a) return a
  const key = a.key
  const schema = b.schema
  if (!posInt(schema) || schema < 1) return bad(400, "format")

  switch (b.action) {
    case "meta": {
      const m = await st.getWithMetadata(mk(key), { type: "json" })
      return { status: 200, body: m ? pubMeta(m.data as Meta) : { exists: false } }
    }

    case "get": {
      const cur = await st.getWithMetadata(mk(key), { type: "json" })
      if (!cur) return bad(404, "empty")
      const m = cur.data as Meta
      const rev = b.rev === undefined ? m.rev : b.rev
      if (!posInt(rev)) return bad(400, "format")
      const v = m.versions.find((x) => x.rev === rev)
      if (!v) return bad(404, "no_version")
      if (v.schema > schema) return bad(409, "schema_old", { cloudSchema: v.schema })     // klien lebih lama daripada data
      const d = await st.getWithMetadata(dk(key, rev, v.n), { type: "json" })
      if (!d) return bad(404, "no_version")
      return { status: 200, body: { careerId: m.careerId, rev, schema: v.schema, club: v.club, season: v.season, at: v.at, data: d.data.data } }
    }

    case "put": {
      if (!validId(b.careerId) || !posInt(b.baseRev) || typeof b.data !== "string") return bad(400, "format")
      if (b.data.length > Math.ceil((MAX_BYTES * 4) / 3) + 8) return bad(413, "too_big", { max: MAX_BYTES })
      if (!/^[A-Za-z0-9+/]+={0,2}$/.test(b.data)) return bad(400, "format")
      const raw = Buffer.from(b.data, "base64")
      if (raw.length > MAX_BYTES) return bad(413, "too_big", { max: MAX_BYTES })
      if (raw.length < 20 || raw[0] !== 0x1f || raw[1] !== 0x8b) return bad(400, "format")   // mesti gzip
      const club = cleanClub(b.club), season = posInt(b.season) ? b.season : 0
      const force = b.force === true

      for (let attempt = 0; attempt < 4; attempt++) {
        const cur = await st.getWithMetadata(mk(key), { type: "json" })
        const m = cur?.data as Meta | undefined
        if (m) {
          if (m.schema > schema) return bad(409, "schema_old", { cloudSchema: m.schema })
          if (!force) {
            // Konflik: kerjaya lain, atau peranti ini tak tahu semakan terkini. Jangan timpa senyap.
            if (m.careerId !== b.careerId || m.rev !== b.baseRev) return bad(409, "conflict", { cloud: pubMeta(m) })
          }
          const day = dayOf(now)
          const count = m.day === day ? m.dayCount : 0
          if (now - m.lastWrite < MIN_GAP_MS || count >= MAX_PER_DAY) return bad(429, "rate")
        } else if (b.baseRev !== 0 && !force) {
          // Peranti ingat semakan N tapi awan kosong: dipadam dari peranti lain. Klien tanya pemain dulu.
          return bad(409, "cloud_deleted")
        }
        const rev = (m?.rev ?? 0) + 1, n = randomBytes(4).toString("hex")
        await st.setJSON(dk(key, rev, n), { data: b.data })
        const ver: Version = { rev, n, schema, club, season, at: now, bytes: raw.length }
        const versions = [ver, ...(m?.versions ?? [])].slice(0, 1 + KEEP_OLD)
        const day = dayOf(now)
        const next: Meta = { careerId: b.careerId, rev, schema, versions, lastWrite: now, day, dayCount: (m && m.day === day ? m.dayCount : 0) + 1 }
        const r = await st.setJSON(mk(key), next, cur ? { onlyIfMatch: cur.etag } : { onlyIfNew: true })
        if (!r.modified) { await st.delete(dk(key, rev, n)).catch(() => null); continue }   // kalah berlumba: cuba semula, mungkin jadi konflik
        for (const old of m?.versions ?? []) if (!versions.some((v) => v.rev === old.rev)) await st.delete(dk(key, old.rev, old.n)).catch(() => null)
        return { status: 200, body: { ok: true, rev, ...pubMeta(next) } }
      }
      return bad(409, "busy")
    }

    case "delete": {
      const list = await st.list({ prefix: base(key) + "/" })
      for (const x of list.blobs) await st.delete(x.key)
      return { status: 200, body: { ok: true } }
    }

    default: return bad(400, "action")
  }
}

// Fungsi berjadual harian: padam data awan bagi kunci yang dibatalkan lebih 30 hari. Penanda revokedAt dicap bila pertama kali dilihat
// (rekod lama tiada revokedAt), jadi 30 hari dikira dari situ. Unrevoke dalam tempoh itu memadam penanda dan data kekal.
export async function purgeRevoked(st: CloudStore, now = Date.now()): Promise<{ stamped: number; purged: number; cleared: number }> {
  const out = { stamped: 0, purged: 0, cleared: 0 }
  for (const b of (await st.list({ prefix: "r/" })).blobs) {
    const cur = await st.getWithMetadata(b.key, { type: "json" }); if (!cur) continue
    const r = cur.data as any
    if (r.status === "active") {
      if (r.revokedAt) { await st.setJSON(b.key, { ...r, revokedAt: undefined }, { onlyIfMatch: cur.etag }); out.cleared++ }
      continue
    }
    if (!r.revokedAt) { if ((await st.setJSON(b.key, { ...r, revokedAt: now }, { onlyIfMatch: cur.etag })).modified) out.stamped++; continue }
    if (now - r.revokedAt < PURGE_AFTER_MS || r.cloudPurged) continue
    for (const x of (await st.list({ prefix: "c/" + b.key.slice(2) + "/" })).blobs) await st.delete(x.key)
    await st.setJSON(b.key, { ...r, cloudPurged: now }, { onlyIfMatch: cur.etag }); out.purged++
  }
  return out
}

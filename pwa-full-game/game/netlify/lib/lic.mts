// Logik lesen. Tiada akses rangkaian atau env di sini supaya boleh diuji dengan stor palsu.
import { createHash, randomBytes, randomInt } from "node:crypto"
import { inboxItch } from "./inbox.mts"

export interface Store {
  getWithMetadata(key: string, o: { type: "json" }): Promise<{ data: any; etag?: string } | null>
  setJSON(key: string, v: unknown, o?: { onlyIfNew?: boolean; onlyIfMatch?: string }): Promise<{ modified: boolean }>
}
export type Verify = (dlKey: string) => Promise<"valid" | "invalid" | "error">
export type Result = { ok: true; token: string } | { ok: false; error: string }

export const MAX_DEVICES = 3
const sha = (s: string) => createHash("sha256").update(s).digest("hex")
const ALPHA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"

export function newLicenseKey(): string {
  const g = () => Array.from({ length: 4 }, () => ALPHA[randomInt(ALPHA.length)]).join("")
  return `PK-${g()}-${g()}-${g()}-${g()}`
}

// Terima kunci mentah, pautan download itch penuh, atau kunci PK. Pulangkan { key, kind } atau null.
export function parseKey(input: unknown): { key: string; kind: "pk" | "itch" } | null {
  if (typeof input !== "string") return null
  let s = input.trim()
  if (s.length > 300) return null
  const m = s.match(/\/download\/([A-Za-z0-9]+)/)
  if (m) s = m[1]
  s = s.replace(/\s+/g, "")
  if (/^pk-/i.test(s)) {
    s = s.toUpperCase()
    return /^PK-[A-Z0-9]{4}(-[A-Z0-9]{4}){3}$/.test(s) ? { key: s, kind: "pk" } : null
  }
  return /^[A-Za-z0-9]{20,64}$/.test(s) ? { key: s, kind: "itch" } : null
}
export const validDevice = (d: unknown): d is string => typeof d === "string" && /^[A-Za-z0-9-]{16,64}$/.test(d)
const rk = (key: string) => "r/" + sha(key)

// via: dari mana peranti diaktifkan (zip atau pwa), untuk kiraan di server. Tiada kesan pada logik lesen.
export const cleanVia = (v: unknown): "zip" | "pwa" | undefined => (v === "zip" || v === "pwa" ? v : undefined)

export async function activate(store: Store, verify: Verify, input: unknown, deviceId: unknown, via?: unknown): Promise<Result> {
  const p = parseKey(input)
  if (!p || !validDevice(deviceId)) return { ok: false, error: "format" }
  const k = rk(p.key)
  let cur = await store.getWithMetadata(k, { type: "json" })
  if (!cur) {
    if (p.kind === "pk") return { ok: false, error: "invalid" }
    const v = await verify(p.key)
    if (v === "error") return { ok: false, error: "itch_unavailable" }
    if (v === "invalid") return { ok: false, error: "invalid" }
    await store.setJSON(k, { src: "itch", status: "active", created: Date.now(), devices: [] }, { onlyIfNew: true })
    cur = await store.getWithMetadata(k, { type: "json" })
    if (!cur) return { ok: false, error: "server" }
  }
  const token = randomBytes(24).toString("hex")
  for (let i = 0; i < 4; i++) {
    const rec = cur!.data
    if (rec.status !== "active") return { ok: false, error: "revoked" }
    const devices = rec.devices.filter((d: any) => d.id !== deviceId)
    if (devices.length >= MAX_DEVICES) return { ok: false, error: "device_limit" }
    devices.push({ id: deviceId, h: sha(token), at: Date.now(), via: cleanVia(via) })
    const r = await store.setJSON(k, { ...rec, devices }, { onlyIfMatch: cur!.etag })
    if (r.modified) {
      if (rec.src === "itch" && !rec.devices.length) await inboxItch(store as any, k.slice(2, 14))   // Inbox admin, best-effort
      return { ok: true, token }
    }
    cur = await store.getWithMetadata(k, { type: "json" })
    if (!cur) return { ok: false, error: "server" }
  }
  return { ok: false, error: "busy" }
}

export type Check = { status: "ok" | "revoked" | "unknown" }
export async function check(store: Store, input: unknown, deviceId: unknown, token: unknown): Promise<Check | { error: string }> {
  const p = parseKey(input)
  if (!p || !validDevice(deviceId) || typeof token !== "string" || token.length > 100) return { error: "format" }
  const cur = await store.getWithMetadata(rk(p.key), { type: "json" })
  if (!cur) return { status: "unknown" }
  if (cur.data.status !== "active") return { status: "revoked" }
  const d = cur.data.devices.find((x: any) => x.id === deviceId)
  return d && d.h === sha(token) ? { status: "ok" } : { status: "unknown" }
}

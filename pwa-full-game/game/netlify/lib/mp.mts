// Multipemain 3.0 (persahabatan). Logik tulen: stor dan jam disuntik supaya boleh diuji tanpa rangkaian.
// Host kira perlawanan; server hanya menyampaikan. Setiap blob ada SATU penulis sahaja supaya tak ada tulisan yang bertindih:
//   <kod>/r  bilik (dibuat host sekali)          <kod>/g  slot kawan (sekali sahaja, onlyIfNew)
//   <kod>/h  keadaan perlawanan (host tulis)     <kod>/i  arahan dan "Sedia" kawan (kawan tulis)
// Chat: setiap pihak simpan mesejnya sendiri dalam blobnya; dikosongkan bila pihak itu keluar, selebihnya dibuang bersama bilik.
import { createHash, randomBytes, randomInt } from "node:crypto"
import { check, parseKey, type Store } from "./lic.mts"

export interface MpStore extends Store {
  list(o?: { prefix: string }): Promise<{ blobs: { key: string }[] }>
  delete(key: string): Promise<void>
}
export type Out = { status: number; body: any }
const bad = (status: number, error: string): Out => ({ status, body: { error } })
const ok = (body: object = {}): Out => ({ status: 200, body: { ok: true, ...body } })

export const CODE_MS = 10 * 60 * 1000          // kod hidup 10 minit
export const ROOM_MS = 60 * 60 * 1000          // bilik dibuang selepas ini, dikira semula setiap sepak mula
export const MAX_BODY = 256 * 1024
export const MAX_STATE = 96 * 1024
export const MAX_CMDS = 40
export const MAX_CHAT = 20
const ALPHA = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  // tanpa 0 O 1 I L
const sha = (s: string) => createHash("sha256").update(s).digest("hex")
export const newCode = () => Array.from({ length: 6 }, () => ALPHA[randomInt(ALPHA.length)]).join("")
const cleanCode = (c: unknown) => {
  if (typeof c !== "string") return null
  const s = c.toUpperCase().replace(/[\s-]/g, "")
  return s.length === 6 && [...s].every((x) => ALPHA.includes(x)) ? s : null
}

// ---------- pembersihan pek pasukan (data daripada peranti lain tak dipercayai)
const FORMS = ["4-4-2", "4-3-3", "4-2-3-1", "4-1-4-1", "4-1-2-1-2", "3-5-2", "3-4-3", "5-3-2", "5-4-1", "4-2-2-2", "4-3-1-2", "3-4-1-2", "4-4-1-1"]
const POS = ["GK", "CB", "RB", "LB", "RWB", "LWB", "DM", "CM", "AM", "RM", "LM", "RWF", "LWF", "CF"]
const ATTR = ["ref", "han", "tck", "mrk", "psn", "hea", "pas", "vis", "crs", "dri", "tec", "fin", "cmp", "pac", "sta", "str"]
const TRAITS = ["lead", "big", "pen", "fk", "hot", "frail", "tough", "fast", "late", "loyal", "money", "slick"]
const LMH = ["L", "M", "H"]
// buang aksara kawalan dan < > supaya teks tak boleh jadi HTML walau di mana ia dipaparkan
const str = (v: unknown, n: number) => (typeof v === "string" ? v.replace(/[<>\u0000-\u001f\u007f]/g, "").trim().slice(0, n) : "")
const num = (v: unknown, lo: number, hi: number, d: number) => (typeof v === "number" && Number.isFinite(v) ? Math.min(hi, Math.max(lo, v)) : d)
const pid = (v: unknown): v is string => typeof v === "string" && /^[A-Za-z0-9_-]{1,24}$/.test(v)
const colour = (v: unknown, d: string) => (typeof v === "string" && /^#[0-9a-fA-F]{6}$/.test(v) ? v : d)

export function cleanPack(k: any): any | null {
  if (!k || typeof k !== "object" || !Array.isArray(k.players) || k.players.length < 11 || k.players.length > 60) return null
  const seen = new Set<string>(), players: any[] = []
  for (const p of k.players) {
    if (!p || !pid(p.id) || seen.has(p.id) || !POS.includes(p.pos) || !p.a || !str(p.name, 40)) return null
    seen.add(p.id)
    const a: Record<string, number> = {}
    for (const x of ATTR) a[x] = num(p.a[x], 1, 20, 8)
    players.push({
      id: p.id, name: str(p.name, 40), pos: p.pos, alt: Array.isArray(p.alt) ? p.alt.filter((x: any) => POS.includes(x)).slice(0, 4) : [],
      age: num(p.age, 15, 45, 25), no: num(p.no, 0, 99, 0), nat: str(p.nat, 3), a, tr: Array.isArray(p.tr) ? p.tr.filter((x: any) => TRAITS.includes(x)).slice(0, 2) : [],
    })
  }
  const id = (v: unknown) => (pid(v) && seen.has(v) ? v : null)
  const form = FORMS.includes(k.form) ? k.form : "4-4-2"
  let lu: any = null
  if (k.lu && FORMS.includes(k.lu.form) && Array.isArray(k.lu.xi) && k.lu.xi.length === 11 && Array.isArray(k.lu.bench))
    lu = { form: k.lu.form, xi: k.lu.xi.map(id), bench: k.lu.bench.slice(0, 12).map(id).filter(Boolean), ment: ["B", "S", "G"].includes(k.lu.ment) ? k.lu.ment : "S" }
  let tac: any = null
  if (k.tac && typeof k.tac === "object") {
    tac = { form: lu?.form ?? form }
    for (const x of ["line", "press", "tempo", "width", "pass"]) tac[x] = LMH.includes(k.tac[x]) ? k.tac[x] : "M"
    if (Array.isArray(k.tac.rl)) tac.rl = k.tac.rl.slice(0, 11).map((r: unknown) => (typeof r === "string" && /^[a-z0-9]{2,4}$/.test(r) ? r : null))
  }
  const kit = Array.isArray(k.kit) ? k.kit : []
  // data kad kelab (dilukis di peranti lawan)
  const d = k.card && typeof k.card === "object" ? k.card : null
  const hex = (x: unknown) => [colour(Array.isArray(x) ? x[0] : null, "#0f8fa8"), colour(Array.isArray(x) ? x[1] : null, "#ffffff")]
  const rt = (x: unknown) => Math.round(num(x, 1, 99, 50))
  const card = d && {
    name: str(d.name, 40) || "Kelab", kit: hex(d.kit), mgr: str(d.mgr, 30), season: str(d.season, 12), tag: str(d.tag, 4), lg: str(d.lg, 30),
    crest: { shape: ["bulat", "perisai", "segi"].includes(d.crest?.shape) ? d.crest.shape : "bulat", txt: str(d.crest?.txt, 3) },
    ovr: rt(d.ovr), att: rt(d.att), def: rt(d.def), mid: rt(d.mid), gk: rt(d.gk), stars: num(d.stars, 0.5, 5, 3), form: FORMS.includes(d.form) ? d.form : form,
    seasons: Math.round(num(d.seasons, 0, 99, 1)), tro: Math.round(num(d.tro, 0, 999, 0)), up: Math.round(num(d.up, 0, 99, 0)), val: num(d.val, 0, 1e12, 0),
  }
  return {
    card,
    name: str(k.name, 40) || "Kelab", mgr: str(k.mgr, 30), tier: num(k.tier, 0, 9, 3), stadium: str(k.stadium, 50), state: str(k.state, 30),
    kit: [colour(kit[0], "#0f8fa8"), colour(kit[1], "#ffffff")], form, lu, tac,
    sp: { pen: id(k.sp?.pen), fk: id(k.sp?.fk), crn: id(k.sp?.crn) }, cap: Array.isArray(k.cap) ? k.cap.slice(0, 3).map(id).filter(Boolean) : [], players,
  }
}

const cleanCmds = (v: unknown) => !Array.isArray(v) ? [] : v.slice(0, MAX_CMDS)
  .filter((x: any) => x && Number.isInteger(x.n) && x.n > 0 && x.c && typeof x.c === "object" && JSON.stringify(x.c).length < 300)
  .map((x: any) => ({ n: x.n, c: x.c }))

// tambah mesej baharu (n lebih besar daripada yang terakhir diterima) pada senarai sendiri
function addChat(prev: any, v: unknown) {
  let chat: { n: number; x: string }[] = prev?.chat ?? [], chatN: number = prev?.chatN ?? 0
  for (const m of Array.isArray(v) ? v.slice(0, 5) : []) {
    if (!m || !Number.isSafeInteger(m.n) || m.n <= chatN) continue
    const x = typeof m.x === "string" ? Array.from(str(m.x, 480)).slice(0, 120).join("") : ""
    if (x) { chat = [...chat, { n: m.n, x }].slice(-MAX_CHAT); chatN = m.n }
  }
  return { chat, chatN }
}

const read = async (st: MpStore, k: string) => (await st.getWithMetadata(k, { type: "json" }))?.data as any
// masa terakhir bilik dianggap segar: dibuat, atau sepak mula terkini (disimpan dalam blob host)
const fresh = async (st: MpStore, code: string, room: any) => Math.max(room.at, (await read(st, code + "/h"))?.kickAt ?? 0)
const drop = async (st: MpStore, code: string) => { for (const x of ["r", "g", "h", "i"]) await st.delete(code + "/" + x).catch(() => null) }

export async function mpAction(lic: Store, st: MpStore, b: any, now = Date.now()): Promise<Out> {
  if (!b || typeof b !== "object") return bad(400, "format")

  if (b.action === "create" || b.action === "join") {
    const r: any = await check(lic, b.key, b.deviceId, b.token)   // kedua-dua pihak perlu kunci aktif
    if (r.error) return bad(400, "format")
    if (r.status !== "ok") return bad(r.status === "revoked" ? 403 : 401, r.status)
    const v = str(b.v, 40)
    if (!v) return bad(400, "format")
    const pack = cleanPack(b.pack)
    if (!pack) return bad(400, "pack")
    const rt = randomBytes(24).toString("hex")
    const kh = sha(parseKey(b.key)!.key)   // hanya hash kunci disimpan

    if (b.action === "create") {
      for (let i = 0; i < 5; i++) {
        const code = newCode()
        const old = await read(st, code + "/r")
        if (old) { if (now - (await fresh(st, code, old)) < ROOM_MS) continue; await drop(st, code) }
        const w = await st.setJSON(code + "/r", { at: now, v, h: sha(rt), kh, pack }, { onlyIfNew: true })
        if (w.modified) return ok({ code, rt, joinBy: now + CODE_MS })
      }
      return bad(503, "busy")
    }

    const code = cleanCode(b.code)
    if (!code) return bad(404, "no_room")
    const room = await read(st, code + "/r")
    if (!room) return bad(404, "no_room")
    if (await read(st, code + "/g")) return bad(409, "full")
    if (now - room.at > CODE_MS) return bad(410, "expired")
    if (room.v !== v) return bad(409, "version")
    if (room.kh === kh) return bad(409, "same_key")   // host dan kawan mesti kunci berbeza (Zonan, 3 Dis)
    const w = await st.setJSON(code + "/g", { at: now, h: sha(rt), pack }, { onlyIfNew: true })   // sekali guna
    return w.modified ? ok({ code, rt }) : bad(409, "full")
  }

  // tindakan seterusnya guna token bilik, bukan kunci lesen
  const code = cleanCode(b.code)
  if (!code || typeof b.rt !== "string" || b.rt.length > 100) return bad(400, "format")
  const room = await read(st, code + "/r")
  if (!room || now - (await fresh(st, code, room)) > ROOM_MS) return bad(404, "no_room")
  const h = sha(b.rt)
  const guest = await read(st, code + "/g")
  const side = h === room.h ? 0 : guest && h === guest.h ? 1 : -1
  if (side < 0) return bad(401, "unknown")
  const mine = code + (side ? "/i" : "/h"), theirs = code + (side ? "/h" : "/i")
  const other = await read(st, theirs)
  // saat sejak pihak lawan kali terakhir menghubungi server (null = belum pernah)
  const peerAge = other ? Math.max(0, now - other.at) : side && room ? Math.max(0, now - room.at) : guest ? Math.max(0, now - guest.at) : null

  if (b.action === "leave") {
    await st.setJSON(mine, { ...(await read(st, mine)), at: now, left: true, chat: [] })
    return ok()
  }

  if (b.action === "host" && side === 0) {
    const prev = await read(st, mine)
    let state = prev?.state ?? null, seq = prev?.seq ?? 0
    if (b.state !== undefined) {
      if (!Number.isInteger(b.seq) || b.seq < 0 || JSON.stringify(b.state).length > MAX_STATE) return bad(413, "too_big")
      state = b.state; seq = b.seq
    }
    // kick = bilangan perlawanan yang sudah disepak mula; naik = had bilik dikira semula
    let kick = prev?.kick ?? 0, kickAt = prev?.kickAt
    if (Number.isInteger(b.kick) && b.kick > kick && b.kick < 1000 && guest) { kick = b.kick; kickAt = now }
    const c = addChat(prev, b.chat)
    await st.setJSON(mine, { at: now, seq, state, left: !!prev?.left, kick, kickAt, ...c })
    // "final" = kawan sudah hantar susunan bersama Sedia; selagi belum, pek semasa dia masuk
    return ok({
      chat: other?.chat ?? [], chatN: c.chatN,
      guest: guest && b.needPack ? other?.pack ?? guest.pack : undefined, final: !!other?.pack, joined: !!guest, joinBy: room.at + CODE_MS,
      cmds: other?.cmds ?? [], ready: other?.ready ?? 0, peerAge, peerLeft: !!other?.left,
    })
  }

  if (b.action === "guest" && side === 1) {
    const ready = Number.isInteger(b.ready) && b.ready >= 0 ? b.ready : 0
    const prev = await read(st, mine)
    let pack = prev?.pack
    if (b.pack !== undefined) { pack = cleanPack(b.pack); if (!pack) return bad(400, "pack") }
    const c = addChat(prev, b.chat)
    await st.setJSON(mine, { at: now, cmds: cleanCmds(b.cmds), ready, left: false, pack, ...c })
    const since = Number.isInteger(b.since) ? b.since : -1
    return ok({
      chat: other?.chat ?? [], chatN: c.chatN,
      got: !!pack, seq: other?.seq ?? 0, state: other && other.seq > since ? other.state : undefined,
      peerAge, peerLeft: !!other?.left,
    })
  }
  return bad(400, "action")
}

// Fungsi berjadual harian: buang bilik lama.
export async function purgeRooms(st: MpStore, now = Date.now()): Promise<number> {
  let n = 0
  for (const x of (await st.list()).blobs) {
    if (!x.key.endsWith("/r")) continue
    const r = await read(st, x.key)
    const code = x.key.slice(0, -2)
    if (r && now - (await fresh(st, code, r)) > ROOM_MS) { await drop(st, code); n++ }
  }
  return n
}

// CORS untuk API awam (activate, check, checkout, stat, cloud, mp). Admin tiada CORS. Zip dibuka dari file:// (asal "null"), jadi perlu "*".
// Selamat: tiada kuki atau kelayakan dihantar, kunci dan token ada dalam badan permintaan, dan kadar dihadkan.
export const CORS: Record<string, string> = {
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "POST, OPTIONS",
  "Access-Control-Allow-Headers": "content-type",
  "Access-Control-Max-Age": "86400",
}
export const preflight = (req: Request): Response | null =>
  req.method === "OPTIONS" ? new Response(null, { status: 204, headers: CORS }) : null
export const jsonCors = (b: unknown, status = 200): Response =>
  Response.json(b, { status, headers: { "Cache-Control": "no-store", ...CORS } })

import { getStore } from "@netlify/blobs";
import type { Context } from "@netlify/functions";

// 本番とプレビューでデータを分ける（プレビューで試しても本番に混ざらない）
export function stores(context: Context) {
  const prod = context.deploy?.context === "production";
  const suffix = prod ? "" : "-preview";
  return {
    logs: getStore({ name: "earth-log" + suffix, consistency: "strong" }),
    images: getStore({ name: "earth-log-images" + suffix, consistency: "strong" }),
    sightings: getStore({ name: "sightings" + suffix, consistency: "strong" }),
    sightingImages: getStore({ name: "sightings-images" + suffix, consistency: "strong" }),
    rate: getStore({ name: "sightings-rate" + suffix, consistency: "strong" }),
  };
}

export function checkPassword(given: unknown): boolean {
  const expected = Netlify.env.get("UPLOAD_PASSWORD");
  if (!expected || typeof given !== "string" || given.length !== expected.length) return false;
  let diff = 0;
  for (let i = 0; i < given.length; i++) diff |= given.charCodeAt(i) ^ expected.charCodeAt(i);
  return diff === 0;
}

export const json = (data: unknown, status = 200) =>
  new Response(JSON.stringify(data), {
    status,
    headers: { "content-type": "application/json; charset=utf-8", "cache-control": "no-store" },
  });

export const sleep = (ms: number) => new Promise((r) => setTimeout(r, ms));

// JPEG から EXIF（撮影位置情報など）を含む APP1 セグメントを取り除く
export function stripJpegMeta(buf: ArrayBuffer): Uint8Array | null {
  const b = new Uint8Array(buf);
  if (b.length < 4 || b[0] !== 0xff || b[1] !== 0xd8) return null;
  const out: Uint8Array[] = [b.subarray(0, 2)];
  let i = 2;
  while (i + 4 <= b.length) {
    if (b[i] !== 0xff) return null;
    const marker = b[i + 1];
    if (marker === 0xda) { out.push(b.subarray(i)); break; } // 画像データ本体以降はそのまま
    const len = (b[i + 2] << 8) | b[i + 3];
    if (len < 2 || i + 2 + len > b.length) return null;
    if (marker !== 0xe1 && marker !== 0xed && marker !== 0xfe) out.push(b.subarray(i, i + 2 + len)); // APP1(EXIF/XMP)・APP13・COMを除外
    i += 2 + len;
  }
  const total = out.reduce((n, x) => n + x.length, 0);
  const res = new Uint8Array(total);
  let o = 0;
  for (const x of out) { res.set(x, o); o += x.length; }
  return res;
}

export async function sha256(text: string): Promise<string> {
  const d = await crypto.subtle.digest("SHA-256", new TextEncoder().encode(text));
  return Array.from(new Uint8Array(d)).map((x) => x.toString(16).padStart(2, "0")).join("").slice(0, 32);
}

import type { Config, Context } from "@netlify/functions";
import { stores, json, stripJpegMeta, sha256 } from "../lib/shared.mts";

// 一般の人からの投稿（目撃・所有）。承認されるまでサイトには出ない。
const MAX_IMAGE = 4 * 1024 * 1024;
const PER_HOUR = 5;
const KINDS: Record<string, string> = { sighted: "SIGHTED", owner: "OWNER" };
const clip = (v: FormDataEntryValue | null, n: number) => (typeof v === "string" ? v.trim().slice(0, n) : "");

export default async (req: Request, context: Context) => {
  let form: FormData;
  try {
    form = await req.formData();
  } catch {
    return json({ error: "送信内容を読み取れませんでした" }, 400);
  }
  // ボット対策（人には見えない欄）
  if (clip(form.get("website"), 200)) return json({ ok: true });

  const kind = clip(form.get("kind"), 20);
  const photo = form.get("photo");
  if (!KINDS[kind]) return json({ error: "「見つけた」か「持っている」を選んでください" }, 400);
  if (form.get("consent") !== "yes") return json({ error: "掲載についての同意にチェックしてください" }, 400);
  if (!(photo instanceof File) || photo.size === 0) return json({ error: "写真を選んでください" }, 400);
  if (photo.type !== "image/jpeg") return json({ error: "写真を読み込み直してください（JPEGのみ対応）" }, 400);
  if (photo.size > MAX_IMAGE) return json({ error: "写真が大きすぎます（4MBまで）" }, 400);

  const { sightings, sightingImages, rate } = stores(context);

  // 連続投稿の制限（IPはハッシュ化して1時間だけ保持）
  const ipKey = await sha256((context.ip || "unknown") + (Netlify.env.get("UPLOAD_PASSWORD") || ""));
  const now = Date.now();
  const recent = (((await rate.get(ipKey, { type: "json" })) as number[] | null) || []).filter((t) => now - t < 3600_000);
  if (recent.length >= PER_HOUR) return json({ error: "短時間に多くの投稿がありました。時間をおいてお試しください" }, 429);
  await rate.setJSON(ipKey, [...recent, now]);

  const clean = stripJpegMeta(await photo.arrayBuffer());
  if (!clean) return json({ error: "写真を読み込めませんでした" }, 400);

  const id = crypto.randomUUID();
  await sightingImages.set(id, clean, { metadata: { contentType: "image/jpeg" } });
  const entry = {
    id,
    kind: KINDS[kind],
    name: clip(form.get("name"), 30),
    place: clip(form.get("place"), 40),
    comment: clip(form.get("comment"), 300),
    date: new Date(now + 9 * 3600_000).toISOString().slice(0, 10).replace(/-/g, "."),
    status: "pending",
    created: new Date(now).toISOString(),
  };
  await sightings.setJSON(id, entry);
  return json({ ok: true });
};

export const config: Config = { path: "/api/sighting-submit", method: "POST" };

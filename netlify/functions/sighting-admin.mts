import type { Config, Context } from "@netlify/functions";
import { stores, checkPassword, json, sleep } from "../lib/shared.mts";

// 投稿の承認・非公開・削除（/upload/ の管理画面から使う）
export default async (req: Request, context: Context) => {
  let form: FormData;
  try {
    form = await req.formData();
  } catch {
    return json({ error: "送信内容を読み取れませんでした" }, 400);
  }
  if (!Netlify.env.get("UPLOAD_PASSWORD")) return json({ error: "アップロード用パスワードがまだ設定されていません" }, 503);
  if (!checkPassword(form.get("password"))) {
    await sleep(1500);
    return json({ error: "パスワードが違います" }, 401);
  }
  const { sightings, sightingImages } = stores(context);
  const action = form.get("action");

  if (action === "list") {
    const { blobs } = await sightings.list();
    const items = (await Promise.all(blobs.map((b) => sightings.get(b.key, { type: "json" })))).filter(Boolean);
    items.sort((a: any, b: any) => String(b.created).localeCompare(String(a.created)));
    return json({ sightings: items });
  }

  const id = typeof form.get("id") === "string" ? String(form.get("id")).slice(0, 80) : "";
  const entry: any = id && (await sightings.get(id, { type: "json" }));
  if (!entry) return json({ error: "投稿が見つかりません" }, 404);

  if (action === "approve" || action === "hide") {
    entry.status = action === "approve" ? "approved" : "hidden";
    if (action === "approve" && !entry.approved) entry.approved = new Date().toISOString();
    await sightings.setJSON(id, entry);
    return json({ ok: true, sighting: entry });
  }
  if (action === "delete") {
    await sightings.delete(id);
    await sightingImages.delete(id);
    return json({ ok: true, deleted: id });
  }
  return json({ error: "不明な操作です" }, 400);
};

export const config: Config = { path: "/api/sighting-admin", method: "POST" };

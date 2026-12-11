// English Jobs Japan weekly roundup for r/EnglishJobsJapan.
// Every Monday (and when a moderator picks "Post this week's jobs now") it reads the roundup the site publishes at
// englishjobsjapan.com/reddit/weekly.json and submits it as a text post. All wording lives on the site, not here.
import { context, createServer, getServerPort, reddit, redis } from "@devvit/web/server";
import { FEED_URL, decide, weekKey } from "../core/roundup.mjs";

const LAST_KEY = "ejj:lastPostedWeek";

async function run(force) {
  const res = await fetch(FEED_URL, { headers: { accept: "application/json" } });
  if (!res.ok) return { posted: false, message: `Could not read the roundup from the site (status ${res.status}).` };
  const feed = await res.json();
  const lastPostedWeek = (await redis.get(LAST_KEY)) || "";
  const d = decide(feed, { lastPostedWeek, force });
  if (!d.post) return { posted: false, message: d.reason };
  const post = await reddit.submitPost({ subredditName: context.subredditName, title: d.title, text: d.text });
  await redis.set(LAST_KEY, weekKey());
  return { posted: true, message: "Posted this week's jobs.", url: post?.url || (post?.permalink ? `https://www.reddit.com${post.permalink}` : "") };
}

function send(rsp, status, body) {
  rsp.writeHead(status, { "content-type": "application/json" });
  rsp.end(JSON.stringify(body));
}

const server = createServer(async (req, rsp) => {
  const path = (req.url || "").split("?")[0];
  try {
    if (req.method === "POST" && path === "/internal/cron/weekly-jobs") {
      const r = await run(false);
      console.log(`[weekly-jobs] ${r.message}`);
      return send(rsp, 200, { status: "ok", ...r });
    }
    if (req.method === "POST" && path === "/internal/menu/post-now") {
      const r = await run(true);
      console.log(`[post-now] ${r.message}`);
      return send(rsp, 200, r.posted && r.url ? { showToast: { text: r.message, appearance: "success" }, navigateTo: r.url } : { showToast: r.message });
    }
    return send(rsp, 404, { status: "not found" });
  } catch (err) {
    console.error(`[ejj-jobs-post] ${err?.stack || err}`);
    if (path === "/internal/menu/post-now") return send(rsp, 200, { showToast: `Could not post: ${err?.message || err}` });
    return send(rsp, 500, { status: "error", message: String(err?.message || err) });
  }
});
server.on("error", err => console.error(`server error; ${err.stack}`));
server.listen(getServerPort());

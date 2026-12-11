// Pure logic for the weekly roundup, kept apart from Reddit's runtime so it can be tested with plain Node.

export const FEED_URL = "https://englishjobsjapan.com/reddit/weekly.json";
export const MIN_JOBS = 3;        // don't post a roundup with fewer jobs than this
export const MAX_AGE_DAYS = 2;    // don't post if the site's file is older than this
const DAY = 864e5, JST = 9 * 36e5;

/** Monday of the current week in Japan time, as YYYY-MM-DD. Used to post at most once a week. */
export function weekKey(now = new Date()) {
  const j = new Date(now.getTime() + JST);
  const monday = new Date(j.getTime() - ((j.getUTCDay() + 6) % 7) * DAY);
  return monday.toISOString().slice(0, 10);
}

/**
 * Decide what to do with the file the site published.
 * @returns {{post: true, title: string, text: string} | {post: false, reason: string}}
 */
export function decide(feed, { lastPostedWeek = "", force = false, now = new Date() } = {}) {
  if (!feed || typeof feed.title !== "string" || typeof feed.body !== "string") return { post: false, reason: "The site's roundup file is missing its title or body." };
  const title = feed.title.trim().slice(0, 300), text = feed.body.trim();
  if (!title || !text) return { post: false, reason: "The site's roundup file is empty." };
  if (text.length > 39000) return { post: false, reason: "The roundup is too long for a Reddit post." };
  if (!(Number(feed.count) >= MIN_JOBS)) return { post: false, reason: `Only ${Number(feed.count) || 0} new jobs this week, so no roundup was posted.` };
  const updated = Date.parse(String(feed.updated || "") + "T00:00:00+09:00");
  if (!Number.isFinite(updated) || now.getTime() - updated > (MAX_AGE_DAYS + 1) * DAY) return { post: false, reason: `The site's roundup file is out of date (last updated ${feed.updated || "unknown"}).` };
  if (!force && lastPostedWeek === weekKey(now)) return { post: false, reason: "This week's roundup was already posted." };
  return { post: true, title, text };
}

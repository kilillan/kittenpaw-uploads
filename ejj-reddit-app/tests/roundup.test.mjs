import test from "node:test";
import assert from "node:assert/strict";
import { decide, weekKey } from "../src/core/roundup.mjs";

const now = new Date("2026-12-14T00:10:00Z"); // Monday 09:10 in Japan
const feed = { week: "2026-12-07", updated: "2026-12-13", count: 20, title: "New jobs", body: "- job" };

test("week key is Monday in Japan time", () => {
  assert.equal(weekKey(now), "2026-12-14");
  assert.equal(weekKey(new Date("2026-12-13T14:59:00Z")), "2026-12-07"); // Sunday 23:59 JST
  assert.equal(weekKey(new Date("2026-12-13T15:00:00Z")), "2026-12-14"); // Monday 00:00 JST
});
test("posts a fresh roundup", () => assert.deepEqual(decide(feed, { now }), { post: true, title: "New jobs", text: "- job" }));
test("posts even when the site file still carries last week's key", () => assert.equal(decide(feed, { now, lastPostedWeek: "2026-12-07" }).post, true));
test("does not post twice in a week", () => assert.equal(decide(feed, { now, lastPostedWeek: "2026-12-14" }).post, false));
test("a moderator can force a second post", () => assert.equal(decide(feed, { now, lastPostedWeek: "2026-12-14", force: true }).post, true));
test("skips a thin week", () => assert.equal(decide({ ...feed, count: 2 }, { now }).post, false));
test("skips a stale file", () => assert.equal(decide({ ...feed, updated: "2026-12-05" }, { now }).post, false));
test("skips a broken file", () => { assert.equal(decide({}, { now }).post, false); assert.equal(decide(null, { now }).post, false); assert.equal(decide({ ...feed, body: " " }, { now }).post, false); });

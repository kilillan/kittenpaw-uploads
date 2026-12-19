# English Jobs Japan long-form videos (YouTube channel "English Jobs Japan", @englishjobsjapan)

One long-form video a day (16:9, about 2 to 3 minutes, fast paced, see Pace). The only purpose is to send the right viewers to the free job board
https://englishjobsjapan.com: people in Japan, or planning to come, who want English-speaking jobs that are not teaching.
The channel was renamed from "Tech How-to" on 2026-12-11. Its Metricool brand is still called "Nature is Lit", blogId 8393196, timezone Asia/Tokyo.
The old career Shorts live in gaishikei/ (see gaishikei/README.md for their topic log); do not repeat their topics word for word.

## Where the numbers come from
- https://englishjobsjapan.com/board.json is rebuilt with the site every day. It holds every open job with the same derived fields the site shows:
  jp (none, conv = N3, n2, n1), jsrc (stated = the posting says it; est or sales = the site's estimate), v (yes, no, ns = not stated), r (category key, names under "categories"),
  et (ft, pt, ct, in), wa (remote, hybrid, onsite), p (pay as posted), pe (the site's pay estimate), isNew, fs (first seen), chk (last checked), path (the job's page on the site).
- Every number said or shown must be computed from that file in the same run, and the video must say the date of the data.
- Be honest about estimates. When a count mixes "stated" and "est", say so in the video (video 1 has a "How we counted" scene). Never present pe (estimated pay) as posted pay.
- Example listings: only jobs with jsrc "stated", a recent chk, and never Uber listings. Say listings close fast.
- Visa or labour-law facts need an official source checked in the same run (Immigration Services Agency, MHLW). If unsure, leave it out.

## Funnel rules (every video)
- englishjobsjapan.com is on screen the whole time (the stage does this) and is said out loud at the end as "English Jobs Japan dot com".
- One spoken reason to visit that the video cannot replace (the full list, today's status, the filters).
- Description: FIRST line is the tracked link to the matching page, e.g. https://englishjobsjapan.com/no-japanese-jobs-japan?ref=yt-SLUGTAG (ref tag: lowercase letters, digits and hyphens, 30 characters or less, starts with yt-). Then one line pointing to the subreddit, https://www.reddit.com/r/EnglishJobsJapan/ (Sam, Dec 11, 2026: every video on this channel links to it, in the description and in the first comment), then chapters, then the method note, then the Amazon block.
- The same tracked link goes in firstCommentText. The end card says "Link in the description" (links are clickable on long-form videos).
- Board pages to link: /no-japanese-jobs-japan, /visa-sponsorship-jobs-japan, /new-jobs-japan-this-week, /high-paying-jobs-japan, /remote-jobs-japan, /english-jobs-tokyo, /part-time-jobs-japan-english, /guides/visa, /guides/gaishikei, /salary/5-million-yen, /companies/, or / when nothing closer fits. Check the page returns 200.
- See what worked: https://englishjobsjapan.com/api/click?days=28 lists visits and apply clicks by source (tag:yt-...).

## Making a video
    python3 -I tools/ejj_video.py ejj/specs/DATE-slug.json --stills     # preview frames, check every one
    python3 -I tools/ejj_video.py ejj/specs/DATE-slug.json              # full render to /home/claude/tts/ejj_<slug>/<slug>.mp4 (+ chapters.txt)
Setup is in tools/README.md (Kokoro TTS in /home/claude/tts). Also needs playwright (pip) and /usr/bin/google-chrome.
A spec is a list of scenes (types: stat, bars, split, tiles, jobs, points, cta, all drawn by tools/ejj/stage.html), each with a short "chapter" (12 characters or less,
it labels a stop on the progress line), an optional longer "chapter_title" for the description, and "beats". A beat is one sentence: "say" is read by the voice
(write numbers, yen, N1, QA and URLs the way they are spoken), "cap" is the caption text with digits and symbols, "show" is how many items of the scene are visible from then on.
The first scene must be the answer itself (no intro, no greeting, no "in this video"); it is on screen from the first frame.
Reference: ejj/specs/2026-12-11-no-japanese-jobs.json (Sam's first video).
Scene type added 2026-12-13: rank (a two-column leaderboard: "items" of {name, value, color, optional rank, note, at}, "start" = first rank number, "max" = value that fills the bar).
Scene type added 2026-12-19: ranges (a pay ladder: "min", "max", "ticks", "unit", "items" of {name, sub, lo, hi, optional label, color, pills}).
Scene type added 2026-12-18: dots (a pay ruler: "values", "min", "max", "ticks", "mark", "notes"). cta also takes "lead" (a line above the address) and "reddit" (shown as "Questions? r/..." under the path); set spec var --warnfg when accent2 is too light for white icon text.
Scene types added 2026-12-12: grid (the board as 100 squares: "groups" of {cells, value, label, note, color}; show 1 = empty grid, show N+1 = group N) and tags (a cloud of names: "tags" list, optional "shift" to rotate colours). cta takes an optional "ask" line (the comment question, revealed last). A spec may set "vars" to override the palette, e.g. {"--bg": "#14152b", "--card": "#1f2143"}.
Data check before counting v = yes: read each vq. On 2026-12-12 one listing (AlphaSights summer associate) was tagged yes although its text says "We don't sponsor visas", so the video counted 26 while the board page showed 27.

## Pace (Sam, 2026-12-11: "make the video more fast paced so people don't click away")
Video 1 was too slow: long sentences, 20 seconds a scene, the picture sitting still for up to 8 seconds. From video 2 on:
- Length 2:00 to 3:00, 350 to 500 spoken words. Cut anything that does not earn its seconds. Keep the honesty notes, but say them in one short sentence.
- One idea per sentence, 12 words or fewer where possible, never over 18. Write the way people talk: contractions (it's, here's, don't), short fragments ("Marriott, eleven."), a question now and then.
- Every sentence puts something new on screen: raise "show" to reveal the next item, or set "hl": N to spotlight item N (it lifts, the rest dim). Never two sentences in a row with the same picture.
- A scene lasts 8 to 14 seconds, so 12 to 16 scenes. Split a long scene into two different scene types instead of talking over one.
- First 10 seconds: the answer (scene 1), then one line that says what is coming and why it is worth staying for. It must be true and paid off later.
- Do not turn the speed above 1.1 to save time; fast speech sounds robotic. Pace comes from short sentences and quick reveals.
- ejj_video.py prints a pace report. Fix every "PACE WARNING" before rendering, except where a number list truly needs it. Target: something new on screen every 3 seconds or less on average, never more than 4.5.
The defaults in ejj_video.py (speed 1.08, short gaps) and stage.html (quick cuts, pop-in, spotlight) already do the rest. Reference for the feel: ejj/pace-example.json (three scenes, 34 seconds, something new every 2 seconds). It is an example of rhythm only, do not publish it or copy its lines.

## Voice
Default voice is af_heart, the model's best-graded voice (am_michael, used in video 1, sounded robotic to Sam). Sam confirmed af_heart on 2026-12-11 for all English videos on all his channels. If he names another voice later, set it as VOICE in ejj_video.py and note it here.
Write "say" text for the ear: spell out numbers and letters ("S A P", "N two"), avoid brackets and slashes, and keep commas where a person would breathe.

## Variety (YouTube demonetizes repetitive, template-looking channels)
The brand frame (logo, URL pill, caption bar, route-line progress) stays. Everything else must change from video to video:
- accent and accent2 colours, light or dark mode, the mix and order of scene types, chart colours, sentence rhythm, the hook.
- Add a new scene type to stage.html when the topic needs one (a map, a timeline, a before/after, a checklist, a ladder). Aim for one new or reworked scene type every few videos.
- Never reuse narration lines. Keep one voice (see Voice) so the channel sounds like one presenter.

## Shorts (Sam, 2026-12-14: Shorts only from now on, no more long-form on this channel)
Put "format": "vertical" in the spec: ejj_video.py renders 1080x1920 and stage.html switches to body.v (single column, larger type, two-line captions,
no station names). Everything stays inside x 60 to 950 and y 150 to 1540 (the bottom 380 px and right 130 px belong to the Shorts and TikTok buttons).
30 to 50 seconds, 80 to 130 spoken words, 5 to 8 scenes. Links are not clickable in Shorts, so the cta scene shows the address big ("url", optional "path" line under it)
and the button should say something like "Type it in your browser". Reference: ejj/specs/2026-12-14-new-jobs-this-week-short.json.
Data note 2026-12-14: isNew is not the same as "fs in the last 7 days" (767 listings first seen that week were not flagged, they came from bulk source imports). Use isNew for the weekly video.
The jp field is noisy on some "conv stated" rows (the quote does not always say N3), so read jq before using a listing as an example.

## Published (newest last; never repeat a topic within 30 days, except the weekly "new jobs this week")
1. 2026-12-11 - 261 Jobs in Japan That Need No Japanese (Not Teaching) - spec 2026-12-11-no-japanese-jobs.json - light mode, teal with orange, scenes: stat, split, bars, tiles, bars, tiles, tiles, bars, jobs, cta - link /no-japanese-jobs-japan?ref=yt-nojp-dec
2. 2026-12-12 - Japan Work Visa Jobs: 26 Listings That Say They Sponsor - spec 2026-12-12-visa-sponsorship.json - dark navy mode (spec "vars"), mint with gold and coral, scenes: stat, grid (new), points, bars, tags (new), bars, tiles, jobs, points, bars, split, points, tiles, cta with on-screen question - link /visa-sponsorship-jobs-japan?ref=yt-visa-dec - vidIQ keyword "japan work visa" (about 25,900 searches a month, competition 16)
3. 2026-12-13 - Japan Jobs: 12 Companies With the Most English Listings - spec 2026-12-13-top-companies.json - light cream paper mode (spec "vars"), indigo with vermilion, scenes: stat, rank (new leaderboard), rank, split, tiles, points, bars, bars, bars, tiles, bars, jobs, points, cta - link /companies/?ref=yt-companies-dec - vidIQ keyword "japan jobs" (about 43,500 searches a month, competition 31)
4. 2026-12-14 - New Jobs in Japan This Week: 247 English-Speaking Listings #shorts - Short (vertical 1080x1920, 46 seconds, 114 words) - spec 2026-12-14-new-jobs-this-week-short.json - dark aubergine mode (spec "vars"), coral pink with marigold, violet and teal, scenes: stat, rank (single column), bars, tiles, jobs, points (one warning), cta with path line and on-screen question - on screen: englishjobsjapan.com/new-jobs-japan-this-week - vidIQ out of credits this run, title phrase from earlier research ("japan jobs")
5. 2026-12-15 - Game Tester Jobs in Japan: 28 Open, 22 Need No Japanese #shorts - Short (vertical 1080x1920, 38 seconds, 99 words) - spec 2026-12-15-game-tester-jobs-short.json - light pea-green "handheld" mode (spec "vars"), deep green with marigold, magenta and blue, scenes: stat, tags (16 languages), rank (single column), tiles (posted pay, place), points (visa catch, close fast), cta with path line and on-screen question - on screen: englishjobsjapan.com/no-japanese-jobs-japan - count = category G listings whose title says tester (28; 22 jp none stated, 20 v no, 21 post hourly pay) - vidIQ had 0 credits and no linked channel this run (credits reset 2026-12-23), topic picked from board clicks (Keywords Studios testers were the third most clicked job) and site searches
6. 2026-12-16 - Hotel Jobs in Japan: 204 Open, 43 OK With Basic Japanese #shorts - Short (vertical 1080x1920, 47 seconds, 128 words) - spec 2026-12-16-hotel-jobs-short.json - dark espresso "night lobby" mode (spec "vars"), copper with brass, snow blue, rose and jade, scenes: stat, bars, grid (first time in a Short; body.v grid made smaller in stage.html so it fits), tiles, jobs (2), points (visa warning, close fast), cta with path line and on-screen question - on screen: englishjobsjapan.com/companies - count = every listing from 17 hotel and resort employers (204; 124 state no Japanese level, 37 state fluent or business, 43 state basic or none, 34 of those at Niseko, Rusutsu and Hakuba ski resorts; 194 do not mention visas) - vidIQ had 0 credits and no linked channel again (credits reset 2026-12-23), topic picked from site searches ("hotel" was the top search) and board clicks (Marriott and Hilton roles in the top 10)
7. 2026-12-17 - Remote Jobs in Japan: 71 Open, Only 6 Say No Japanese #shorts - Short (vertical 1080x1920, 44 seconds, 113 words) - spec 2026-12-17-remote-jobs-short.json - light sky-blue "morning desk" mode (spec "vars"), cobalt with tangerine, teal, violet and rose, scenes: stat, bars, split (first time in a Short; body.v split legend made compact in stage.html so 4 parts fit), jobs (2, one no-Japanese and one business-Japanese for contrast), points (visa, location, close fast), cta with path line and on-screen question - on screen: englishjobsjapan.com/remote-jobs-japan - count = wa remote AND location text says remote (71, same set as the board page; wa remote alone is 130): 35 state N2 or N1, 24 state no level, 6 state none, 6 none by estimate; visa ns 58, no 10, yes 3 - vidIQ had 0 credits and no linked channel again (credits reset 2026-12-23), topic picked from the ideas list and board page visits
8. 2026-12-18 - Part-Time Jobs in Japan: 53 Open, 13 Need No Japanese #shorts - Short (vertical 1080x1920, 48 seconds, 129 words) - spec 2026-12-18-part-time-jobs-short.json - dark charcoal "night shift" mode (spec "vars"), electric violet with lime, coral and sky blue, scenes: stat, tiles (Japanese level), rank (single column, places), dots (new: a pay ruler, one dot per posted hourly rate), jobs (2, posted pay), points (visa, student permit, fill quickly), cta with the new end card lines ("lead" = Find these jobs at, "reddit" = Questions? r/EnglishJobsJapan, Sam's rule 2026-12-17) and on-screen question - on screen: englishjobsjapan.com/part-time-jobs-japan-english - count = et pt (53, same set as the board page; none 13 = 9 stated + 4 est, conv 9, n2 or n1 31 with 14 est; pay posted on 24, 21 hourly starting 1,200 to 2,000 yen; visa ns 42, no 9, yes 2) - student permit fact (up to 28 hours a week) checked on the Immigration Services Agency page moj.go.jp/isa/applications/procedures/nyuukokukanri07_00045.html - vidIQ had 0 credits and no linked channel again (credits reset 2026-12-23), topic picked from the ideas list (not done before) and channel data (explainers for people already in Japan get the most views)
9. 2026-12-19 - Highest Paying Jobs in Japan: 122 Post ¥10M+, 17 No Japanese #shorts - Short (vertical 1080x1920, 48 seconds, 126 words) - spec 2026-12-19-high-paying-jobs-short.json - light blush "ledger" mode (spec "vars"), raspberry with gold, indigo and teal, scenes: stat, bars (Japanese level), tiles (tech roles, top company, visa), ranges (new: a pay ladder, one floating bar per posted range), points (few post pay, top of range, close fast), cta with lead, path line, reddit line and on-screen question - on screen: englishjobsjapan.com/high-paying-jobs-japan - count = posted yearly pay whose top reaches 10M yen (122 from 39 companies, same set as the board page; n1 70 with 10 est, n2 25, conv 10, none 17 = 16 stated + 1 est; Technical 60; Money Forward 29; visa ns 114, yes 7, no 1; 57 start at 10M or more, 65 only reach it at the top of the range; 441 of 3,282 listings post pay) - vidIQ had 0 credits again (resets 2026-12-23; the video idea tool now costs 10 credits), topic picked from the ideas list and the prompt examples - thumbnail rendered locally (Canva out of AI credits, failed twice)

## Topic ideas (pick by data, see the task prompt)
- Leaving ALT or eikaiwa: jobs you can actually move into (entry-level, jp none or conv) -> the paths pages
- N3 vs N2 vs N1: what jobs each level gets you (counts and examples per level)
- New English-speaking jobs in Japan this week (isNew) -> /new-jobs-japan-this-week (weekly, Mondays; done 2026-12-14, next 2026-12-21)
- The highest-paying English-speaking jobs in Japan (posted pay only) -> /high-paying-jobs-japan (done 2026-12-19 as a Short; not again before 2027-01-18)
- What is a gaishikei? Foreign companies hiring in Japan -> /guides/gaishikei and /companies/
- Remote jobs you can do from Japan in English (and the right-to-work catch) -> /remote-jobs-japan (done 2026-12-17 as a Short; not again before 2027-01-16)
- Part-time and internship jobs in English -> /part-time-jobs-japan-english (part-time done 2026-12-18 as a Short; not again before 2027-01-17; internships, et in = 79 listings, still open as their own Short)
- Entry-level jobs in Japan for English speakers
- Jobs in Japan that say "no visa sponsorship": who they suit (people already holding a work status) -> /visa-sponsorship-jobs-japan
- Moving to Japan for work: what the board shows for people applying from overseas (vidIQ: "moving to japan" about 32,600 searches a month, competition 31)
- Hotel jobs in Japan for English speakers: Marriott and Hilton added 75 listings in one week (2026-12-13); most do not state a Japanese level, so say that -> /companies/ (hotels also led the new listings on 2026-12-14: Marriott 30, Hilton 13, The Peninsula Tokyo 10) (done 2026-12-16 as a Short; not again before 2027-01-15)
- Which companies post their pay in Japan (posted pay only; Money Forward posts it on nearly every listing) -> /high-paying-jobs-japan
- JLPT N2 jobs: what stated N2 and N1 listings look like (vidIQ: "jlpt n2" about 118,000 searches a month, competition 42)
- Game testing and localization jobs in Japan in your own language (Keywords Studios, Side) -> /no-japanese-jobs-japan (done 2026-12-15 as a Short; not again before 2027-01-14)

## Keyword research with vidIQ (required before every video, Sam's rule from 2026-12-12)
Before choosing a topic or writing a title, use the vidIQ connector (find its tools with ToolSearch, query "vidiq"):
- `vidiq_youtube_video_idea` (free, runs in the background, poll with `vidiq_job_poll`) for ideas and what is working on the channel. The Kitten Paw channel ID is UCmqBViCbHVO3VVQsvNC_8jw; for channels not linked in vidIQ, describe the niche in the prompt instead.
- `vidiq_keyword_research` (5 credits) on the 1 or 2 candidate topics: compare search volume and competition, and take the exact phrasing people search for.
- `vidiq_youtube_search` (5 credits) when you need to see how crowded a topic is and how recent the rival videos are.
Pick the topic with real search volume and the lowest competition that also has a confirmed fix, put the strongest keyword at the start of the title, and reuse the related keywords in the description and tags. Keep credit use to about 15 a run. If vidIQ is not available in the session, say so in the report and fall back to the Metricool data and web research.
- Jobs in Japan that post their pay: only 21 of 247 new listings did on 2026-12-14 -> /high-paying-jobs-japan
- Internships in Japan in English (11 new the week of 2026-12-14) -> /part-time-jobs-japan-english
- Site searches worth a Short (api/click top_searches, 2026-12-15): security, hotel, driver, Fukuoka, data analyst
- Ski season jobs in Japan in English (Niseko, Rusutsu, Hakuba): 34 of the 43 hotel listings that accept basic or no Japanese were at ski resorts on 2026-12-16 -> /companies
- Site searches still open for a Short (2026-12-16): security, driver, Fukuoka, Nagoya, data analyst
- Paid clinical trials in Japan in English: /paid-clinical-trials-japan was the second most visited board page and the two most clicked listings on 2026-12-17 (check the page returns 200; state only what the listings say)
- Site searches still open for a Short (2026-12-17): data, security, driver, Fukuoka, Nagoya, designer
- Site searches still open for a Short (2026-12-18): data, security, driver, Fukuoka, Nagoya, designer, IT
- Jobs in Japan for international students: which listings fit a 28-hour week (part-time and internships; state only the Immigration Services Agency rule that was checked)
- Site searches still open for a Short (2026-12-19): data, security, driver, Fukuoka, Okinawa, Nagoya, designer, IT
- Jobs in Japan that pay 10M yen with N2 or less (35 of 122 on 2026-12-19) or "what salary do tech jobs in Japan post" (Money Forward, Recho, LY Corporation post ranges)

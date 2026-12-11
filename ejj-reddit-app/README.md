# ejj-jobs-post

A small Reddit app for r/EnglishJobsJapan. Every Monday at 09:10 Japan time it posts a roundup of the jobs added to
englishjobsjapan.com in the past week. Moderators can also post it on demand from the subreddit menu
("Post this week's jobs now").

The app does not decide what goes in the post. The site builds the title and body every day and publishes them at
https://englishjobsjapan.com/reddit/weekly.json (see "Weekly roundup" in `build.mjs` of the `nextstop` repo). To change
the wording or which jobs are picked, edit the site. The app only needs re-uploading if the schedule or the rules below change.

## What it does on each run

1. Reads the roundup file from the site.
2. Skips the post if the file is broken, more than 2 days old, or lists fewer than 3 jobs.
3. Skips the post if one was already made this week (the menu button ignores this check).
4. Submits a text post to the subreddit it is installed in, as the app's own account.

It stores one value (the week it last posted) and nothing about Reddit users.

## Fetch Domains

- `englishjobsjapan.com`: the job board run by the subreddit's moderators. The app reads one public JSON file from it
  (the weekly roundup). Nothing is sent to it.

## First-time setup (needs a computer with Node.js 22 or newer)

    git clone https://github.com/kilillan/kittenpaw-uploads && cd kittenpaw-uploads/ejj-reddit-app
    npm install
    npx devvit login          # opens Reddit in the browser; sign in as the subreddit's moderator account
    npm run upload            # builds and uploads a private version of the app
    npm run install-app       # installs it on r/EnglishJobsJapan

Then open r/EnglishJobsJapan, open the subreddit's "..." menu and choose "Post this week's jobs now" to test it.

If the test says it could not read the roundup from the site, Reddit has not approved the fetch domain yet. Check the
app's page at https://developers.reddit.com/apps/ejj-jobs-post and try again once the domain shows as approved.

A private upload can only be installed on subreddits with fewer than 200 members. Before the subreddit passes that,
run `npx devvit publish` to send the app for Reddit's review (it stays unlisted).

## Development

    npm test         # logic tests, no Reddit connection needed
    npm run build    # bundles the server to dist/server/index.cjs

The schedule is the `cron` line in `devvit.json`, in UTC (`10 0 * * 1` is Monday 00:10 UTC, 09:10 in Japan).

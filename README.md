# Contest Sync (free)

LeetCode + CodeChef + Codeforces contests in Apple Calendar on Mac and iPhone,
with a 30-minute reminder, auto-updated every 6 hours.

## One-time setup (about 5 minutes)
1. Create a free GitHub account, then a **new public repository** (e.g. `contest-sync`).
2. Upload everything in this folder, including the hidden `.github` folder, to the repo's `main` branch.
   (Easiest: install GitHub Desktop, or run `git init && git add . && git commit -m init && git push`.)
3. In the repo: **Settings > Pages > Build and deployment > Source = GitHub Actions**.
4. Go to the **Actions** tab, open "Update contest calendar", click **Run workflow**.
5. Your feed URL is: `https://<your-username>.github.io/<repo-name>/contests.ics`

## Subscribe on Mac
Calendar > **File > New Calendar Subscription...** > paste the URL.
Set **Location = iCloud** (this is what syncs it to your iPhone) and Auto-refresh = Every Hour.

## iPhone
If you chose iCloud above, it appears automatically. Otherwise:
Settings > Calendar > Accounts > Add Account > Other > **Add Subscribed Calendar** > paste the URL.

## Customize
Edit `REMINDER_MINUTES` in `contests.py`, or the cron line in `update.yml`.

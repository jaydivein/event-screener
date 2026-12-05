# JayDiveIn Event Explorer

Static dashboard with an hourly GitHub Actions calendar collector. Discord is a placeholder for a later authorized integration.

1. Upload the contents of this folder (including `.github/workflows/pages.yml`) to the repository root on main.
2. In Settings > Secrets and variables > Actions, add a repository secret named `MEETUP_GROUPS`, containing newline-separated group slugs from the separately supplied private list. Only include groups you are comfortable having represented on a public website; event/group names in the deployed data may reveal interests. Do not upload the private list to a public repository.
3. In Settings > Pages, select GitHub Actions as the source.
4. Open Actions > Refresh and deploy events > Run workflow. Check its logs, then visit the deployment URL.

The collector requests public ICS feeds with no authentication, waits between requests, excludes non-explicitly-public and cancelled events, and publishes basic event metadata only. If all feeds fail, deployment stops. Partial failures are counted on the dashboard. Actual GitHub runner access and provider permissions/terms still need validation; use only permitted feeds and stop or reduce frequency if blocked. Scheduled runs may be delayed. No private Discord events or credentials should enter a public website. Reload data only retrieves the latest deployed dataset.

Online-only version: the collector uses location, title and explicit description clues to identify online participation. This is heuristic, not authoritative; ambiguous events are excluded, and occasional misclassification is possible. The UI also enforces online-only filtering.

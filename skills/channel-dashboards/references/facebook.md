# Facebook dashboard

## Links

| I want to know | Open |
|---|---|
| How is the Page or profile doing this month? Uses whichever Page you are switched to | `https://www.facebook.com/professional_dashboard/` |
| Ask Meta's content assistant about this Page | `https://www.facebook.com/professional_dashboard/creator_assistant` |
| Views, viewers, follows by day | `https://business.facebook.com/latest/insights/overview?asset_id={PAGE_ID}` |
| Who follows the Page: age, gender, city, country? | `https://business.facebook.com/latest/insights/people?asset_id={PAGE_ID}` |
| Every published post with views, viewers, average play time, 3-second views | `https://business.facebook.com/latest/posts/published_posts?asset_id={PAGE_ID}` |
| What is scheduled? | `https://business.facebook.com/latest/posts/scheduled_posts?asset_id={PAGE_ID}` |
| One reel: retention curve, traffic source, age and gender | `https://business.facebook.com/latest/insights/object_insights/?asset_id={PAGE_ID}&content_id={CONTENT_ID}` |

If one fails, use the click path in `../assets/dashboards.json`.

Two places show Page numbers. Read both. Meta is renaming the professional dashboard to Creator Dashboard, so either name may appear.

| | Meta Business Suite | Professional dashboard |
|---|---|---|
| Address | `business.facebook.com/latest/...` | `facebook.com/professional_dashboard/` |
| Picks the Page by | `asset_id` in the link | whichever Page you are switched to |
| Best for | the table of every post, one reel's retention | a monthly summary, the content assistant |

## Every post

**Content > Published**. Scroll until all rows load, then add columns: views, viewers, average play time, 3-second views, follows. Views and viewers are different: one person can count for several views.

## One reel

Click the title in that list. You get the retention curve, the second where most people leave, the share that came from recommendations against followers, and age and gender once there are enough viewers.

## Things to know

- Numbers lag by several hours. A reel can show single digits for hours and be fine.
- Demographics in the Audience page describe **followers**. The people watching a reel can be quite different; check the reel's own page.
- After using the professional dashboard for a Page, switch back to the profile you started from, so nothing is later posted from the wrong identity.
- The share button in the reel composer publishes at once unless "Schedule" is selected. This skill does not post, but people who go there to check numbers have hit it.

# YouTube Shorts audience plan

Use this 90-day experiment with the [Sports Shorts workflow](SHORTS_FACTORY.md) and [current settings](config.json). Day 1 begins when the operator starts the experiment. This plan creates no jobs, schedules or approvals.

## US faceless comedy and monetization

Pocket Drama is a separate US English experiment. Try the snooze story first, then the shipping charge and group dinner. Compare US engaged views, average percentage viewed and subscribers gained per 1,000 engaged views at the same age. Treat unavailable data as unknown. Review retention at the first reveal and the ending. Use original premises and varied staging. [YouTube's policy](https://support.google.com/youtube/answer/1311392?hl=en) excludes mass-produced, repetitive content from monetization.

The channel-wide goal is ads and Premium eligibility. Use `tools/shorts.ps1 eligibility` to read the latest local snapshot. To add a new observation, run `tools/shorts.ps1 eligibility --record YYYY-MM-DD SUBSCRIBERS HOURS_365D SHORTS_90D` with the date and whole counts from Studio's Earn tab. Each observation is stored under `analytics/eligibility/`. This does not connect to a channel. Use qualified counts from Earn even if the public view count is higher. US targeting guides creative choices. It does not restrict the tracker to US viewers.

| New applicant targets | Subscribers | Qualified Shorts views in 90 days | Alternative qualified hours in 365 days |
|---|---:|---:|---:|
| [Through January 31, 2027](https://support.google.com/youtube/answer/72851?hl=en) | 1,000 | 10 million | 4,000 |
| [From February 1, 2027](https://support.google.com/youtube/answer/12843009?hl=en) | 1,000 | 20 million | 8,000 |

You need the subscribers and either performance measure. The windows roll daily. At two public Shorts per day for a full 90 days, 20 million qualified views would average about 111,112 per Short if all views came from those 180 uploads. Use this only to gauge the scale of the goal. Shorts Feed time does not contribute to the watch-hour route. A separate original long-form series can build eligible hours. YouTube reviews applications. From February 1, 2027, its announced monthly Shorts Creator Pool requirement is 10 million qualified Shorts views over the prior 90 days, separate from entry.

## Sports audience and creative brief

Start with one English-language sports comedy channel. Make the US the primary test. Track the UK, Canada and Australia separately. Watch for interest from Spain before investing in a Spanish-language pilot. Keep the channel focused on original fictional skits and what-if stories. Other niches in the proposal would need their own research, fact-checking and production workflow.

Before writing, record the target market, sport, format, opening action, payoff and one thing to test in the planning notes. Use plain English narration, titles, descriptions and captions. Pick a visual gag that works muted. Check recent scripts for repeated premises. Make sure the selected [animation treatment](../core/animation-styles.md) works with the available scene actions.

For example, test whether a basketball skit holds attention better when the hoop dodges the shot in the first two seconds or when the player predicts the dodge first. Use distinct stories with comparable lengths. Avoid posting near-duplicate edits.

## Timing experiments

| Philippine time | Audience hypothesis | What to compare |
|---|---|---|
| 9 AM | US and Canada, especially Eastern time | First-week US and Canadian engaged views, separately |
| 4 AM | UK and mainland Spain | UK results and any Spanish audience for English audio |
| 6 PM | Australia | Australian engaged views and average percentage viewed |

Start with the 9 AM slot. Rotate the other two across comparable days. If there is only one strong cut, use a single slot. The factory limits both uploads and releases to two per Philippine day. Check local daylight saving time before choosing a date. [YouTube's recommendation guidance](https://support.google.com/youtube/answer/16533387?hl=en) says timing can affect early viewing but has no known long-term advantage.

## First 90 days

| Days | Work | Decision at the end |
|---|---|---|
| 1–15 | Review regional interest with the factory's ideas command and comparable Google Trends exports. Prepare private 20–35 second pilots for two sports, each with a skit and a what-if story. | Pick the clearest original concepts after checking the hook, sound, captions and ending. |
| 16–30 | For individually authorized releases, compare openings while keeping sport, length and time slot similar. Record results at comparable ages. | Keep a hook if it repeatedly improves retention without losing US engaged views. Collect more data when results conflict. |
| 31–60 | Test time slots with similar formats and a balanced mix of weekdays. Reuse production and QA tools. Review each story, rights, audience setting and disclosures. | Keep a manageable cadence. If quality falls, reduce volume. |
| 61–90 | Compare country results, retention, subscriber gains and production cost. Review revenue only where available. | Choose the strongest repeatable series. Consider a Spanish pilot if Spain shows sustained demand across multiple stories. |

## Read the results

Use the [analytics steps](SHORTS_FACTORY.md#research-and-feedback) for confirmed public videos at 24 hours, 72 hours, 7 days and 28 days. For a fair comparison use the same age for every video. Record each video's job ID, tested variable, PHT slot, total engaged views, engaged views per country, average percentage viewed and subscribers gained. Leave unavailable metrics blank.

Use both US engaged views and their share of total engaged views. For example, 2,000 US engaged views out of 8,000 total is 25%. Missing country rows can understate the share. Compare group medians and inspect retention around the hook and payoff. A higher share with fewer US viewers is a mixed result.

The factory's `learn` command combines all five countries when scoring sports. It uses one snapshot per video from age 168 hours up to but excluding 192 hours. A sport needs at least eight qualifying videos before its weight can change. Check individual country rows separately for the US decision.

## Revenue assumptions

[YouTube allocates Shorts revenue by country](https://support.google.com/youtube/answer/12504220?hl=en) using eligible engaged views for participating creators. [AIR Media-Tech's sample](https://air.io/en/air-data-findings/youtube-shorts-rpm-vs-long-form-how-much-do-shorts-earn-in-2026) reports US $0.328, Australia $0.193, UK $0.166 and Canada $0.165 per thousand views. The proposed Spain figure lacks confirmation in that table. These third-party figures do not establish a payout or a ranking for this channel.

For a monetized channel, 10 million engaged views at a hypothetical blended $0.10 per thousand would yield $1,000 before costs and taxes. At $0.328 the same calculation gives $3,280. Use actual estimated revenue divided by engaged views times 1,000 once available. The factory reports that metric per video across countries.

Review originality across the whole channel. [YouTube's monetization policy](https://support.google.com/youtube/answer/1311392?hl=en) excludes repetitive, mass-produced content. A technical QA pass still requires human review and separate authorization for the exact cut, channel and time.

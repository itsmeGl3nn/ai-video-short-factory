"""Offline Studio Earn snapshots. No inference from ordinary views or private runs."""
from datetime import date, datetime
from math import ceil
from workflows.core.files import lock, read_json, save
from .delivery import PHT

CHANGE = date(2027, 2, 1)


def progress(snapshot, today):
    subs = snapshot["subscribers"]
    hours = snapshot["qualified_watch_hours_365d"]
    views = snapshot["qualified_shorts_views_90d"]
    if any(type(n) is not int or n < 0 for n in (subs,hours,views)):
        raise ValueError("Enter nonnegative whole numbers from Studio Earn.")
    if date.fromisoformat(snapshot["as_of"]) > today:
        raise ValueError("Snapshot cannot be in the future.")

    def target(goal_hours, goal_views):
        return dict(subscribers=1000, subscribers_needed=max(0,1000-subs),
                    either=dict(qualified_shorts_views_90d=goal_views,
                                shorts_views_needed=max(0,goal_views-views),
                                qualified_watch_hours_365d=goal_hours,
                                watch_hours_needed=max(0,goal_hours-hours)),
                    full_window_daily_shorts_average=ceil(goal_views/90))

    report = dict(studio_earn=snapshot, rules_as_of=today.isoformat(),
                  scope="New YPP ads and Premium entry. Subscriber target plus either rolling threshold. YouTube review still required.",
                  notes="Shorts Feed hours do not count. Daily averages assume a full 90 days. Older views and hours expire.",
                  sources=["https://support.google.com/youtube/answer/72851?hl=en",
                           "https://support.google.com/youtube/answer/12843009?hl=en"])
    if today < CHANGE:
        report["through_2027_01_31"] = target(4000,10_000_000)
    report["from_2027_02_01"] = target(8000,20_000_000)
    report["shorts_pool_from_2027_02_01"] = "Separate monthly earnings requirement after admission. Maintain 10M qualified Shorts views over 90 days."
    return report


def tracker(home, record=None):
    folder = home/"analytics/eligibility"
    folder.mkdir(parents=True,exist_ok=True)
    today = datetime.now(PHT).date()
    with lock(folder):
        if record:
            day, subs, hours, views = record
            snapshot = dict(as_of=date.fromisoformat(day).isoformat(),subscribers=int(subs),
                            qualified_watch_hours_365d=int(hours),qualified_shorts_views_90d=int(views))
            progress(snapshot,today)
            path = folder/(snapshot["as_of"]+".json")
            if path.exists() and read_json(path)!=snapshot:
                raise ValueError("A different snapshot already exists for that date.")
            if not path.exists():
                save(path,snapshot)
        latest = max(folder.glob("????-??-??.json"),default=None)
        if not latest:
            raise ValueError("Use --record YYYY-MM-DD SUBSCRIBERS HOURS VIEWS from Studio Earn.")
        return progress(read_json(latest),today)

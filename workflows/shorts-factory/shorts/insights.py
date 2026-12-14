"""Rank pitches from optional external signals. Keep observed results apart from guesses."""
from collections import defaultdict
import csv
from datetime import datetime,timedelta,timezone
import http.client
import json
import os
from statistics import median
from urllib.parse import urlencode
from workflows.core.files import read_json, save, lock
from .production import now, STORIES
from .delivery import moment, PHT

PITCHES = {
    "basketball": ("What if the hoop could dodge?", "The teammate who calls every miss a pass"),
    "soccer": ("What if every pass came with a return policy?", "The teammate who actually wanted water"),
    "american-football": ("What if the ball picked its receiver?", "The quarterback who practices celebrations first"),
    "racing": ("What if the slowest car won?", "Two drivers too polite to overtake"),
    "hockey": ("What if the puck kept coming back?", "The player who celebrates during warmups"),
}


def fetch(host,path,params,headers):
    conn = http.client.HTTPSConnection(host,timeout=35)
    try:
        conn.request("GET",path+"?"+urlencode(params),headers=headers)
        response = conn.getresponse()
        if response.status!=200:
            raise ValueError(f"{host} HTTP {response.status}. Check scopes and API quota.")
        return json.loads(response.read())
    finally:
        conn.close()


def signals(home, region, sport):
    cache = home/"analytics/cache/trends"
    cache.mkdir(parents=True,exist_ok=True)
    file = cache/f"{datetime.now(PHT).date()}-{region}-{sport}.json"
    if file.exists():
        return read_json(file)
    key = os.getenv("SHORTS_YOUTUBE_DATA_API_KEY")
    if not key:
        raise ValueError("Set SHORTS_YOUTUBE_DATA_API_KEY for online topic research.")
    params = dict(part="snippet",type="video",q=sport.replace("-"," ")+" comedy #shorts",
                  videoDuration="short",order="viewCount",regionCode=region,maxResults=3,
                  publishedAfter=(datetime.now(timezone.utc)-timedelta(days=14)).isoformat().replace("+00:00","Z"))
    headers = {"X-Goog-Api-Key":key}
    def api(endpoint,params):
        return fetch("www.googleapis.com","/youtube/v3/"+endpoint,params,headers)["items"]
    ids = [x["id"]["videoId"] for x in api("search",params)]
    rows = api("videos",dict(part="snippet,statistics",id=",".join(ids))) if ids else []
    data = [dict(title=r["snippet"]["title"],views=int(r["statistics"].get("viewCount",0)),
                 url="https://www.youtube.com/watch?v="+r["id"]) for r in rows]
    save(file,data)
    return data


def ideas(home,config,region="US",online=False,trends=None,kind=None):
    lifestyle = config["niche"]=="lifestyle"
    kind = kind or ("skit" if lifestyle else "what-if")
    stories = read_json(STORIES) if lifestyle else {}
    if region not in config["audience_geo"] or kind not in config["formats"]:
        raise ValueError("Use a configured audience region and format.")
    folder = home/"analytics/lifestyle" if lifestyle else home/"analytics"
    analytics = folder/"topic_weights.json"
    weights = read_json(analytics) if analytics.exists() else {}
    interest = {}
    if trends:
        with trends.open(encoding="utf-8-sig") as f:
            rows = list(csv.reader(f))
        start = next(i for i,r in enumerate(rows) if r and r[0].lower() in ("day","week","month","time"))
        for j,heading in enumerate(rows[start][1:],1):
            sport = heading.split(":")[0].strip().lower().replace(" ","-")
            values = [int(r[j]) for r in rows[start+1:] if len(r)>j and r[j].isdigit()]
            if len(values)>=2:
                interest[sport] = values[-1]-values[-2]
    result = []
    for sport,base in config["topics" if lifestyle else "sports"].items():
        examples = signals(home,region,sport) if online else []
        views = [r["views"] for r in examples]
        weight = weights.get(sport,1)
        score = base*weight+max(-10,min(10,interest.get(sport,0)/3))
        if views:
            score += min(10,median(views)/100000)
        subject = (dict(niche="lifestyle",topic=sport,pitch=stories[sport]["title"]) if lifestyle
                   else dict(sport=sport,pitch=PITCHES[sport][int(kind=="skit")]))
        result.append(dict(**subject,format=kind,
                           base=base,feedback=weight,region=region,score=round(score,2),
                           trends_delta=interest.get(sport),recent_short_videos=examples))
    result.sort(key=lambda r:-r["score"])
    folder.mkdir(parents=True,exist_ok=True)
    save(folder/"ideas.json",result)
    return result


def collect(job,remote,channel,monetary=False):
    receipt = read_json(job/"07_publish_receipt.json")
    if receipt["status"]!="published" or receipt["channel"]!=channel or remote.channel()!=channel:
        raise ValueError("Require a confirmed publication on the connected sports channel.")
    start = moment(receipt["metadata"]["status"]["publishAt"])
    today = datetime.now(timezone.utc)
    def report(metrics,dimensions=None):
        params = dict(ids="channel==MINE",startDate=(start-timedelta(days=1)).date().isoformat(),
                      endDate=today.date().isoformat(),filters="video=="+receipt["video_id"],metrics=metrics)
        if dimensions:
            params["dimensions"] = dimensions
        data = fetch("youtubeanalytics.googleapis.com","/v2/reports",params,{"Authorization":"Bearer "+remote.token})
        return [dict(zip([c["name"] for c in data["columnHeaders"]],r)) for r in data.get("rows",[])]
    counts = "views,engagedViews,averageViewDuration,averageViewPercentage"
    summary = report(counts+",likes,comments,shares,subscribersGained")
    if not summary:
        raise ValueError("YouTube has no analytics rows yet. Retry after reporting catches up.")
    metrics = summary[0]
    revenue = report("estimatedRevenue") if monetary else []
    engaged = metrics["engagedViews"]
    rpm = revenue[0]["estimatedRevenue"]*1000/engaged if revenue and engaged else None
    report_data = dict(video_id=receipt["video_id"],channel=channel,as_of=now(),metrics=metrics,
                       age_hours=int((today-start).total_seconds()/3600),
                       countries=report(counts,"country"),sources=report("views","insightTrafficSourceType"),
                       retention=report("audienceWatchRatio","elapsedVideoTimeRatio"),
                       estimated_revenue_per_1k_engaged_usd=rpm,stayed_to_watch=None)
    save(job/"analytics"/today.strftime("%Y%m%dT%H%M%SZ.json"),report_data)
    return report_data


def learn(home,niche="sports"):
    folder = home/"analytics/lifestyle" if niche=="lifestyle" else home/"analytics"
    folder.mkdir(parents=True,exist_ok=True)
    groups = defaultdict(list)
    for path in (home/"runs").glob("*/07_publish_receipt.json"):
        receipt = read_json(path)
        if receipt["status"]!="published":
            continue
        job = path.parent
        samples = [read_json(p) for p in sorted((job/"analytics").glob("*.json"))]
        week = next((s for s in samples if 168<=s["age_hours"]<192 and
                     s["video_id"]==receipt["video_id"] and s["channel"]==receipt["channel"]),None)
        if week:
            spec = read_json(job/"02_script.json")
            if spec.get("niche","sports") != niche:
                continue
            audience = read_json(job/"config.json")["audience_geo"]
            targets = sum(r["engagedViews"] for r in week["countries"] if r["country"] in audience)
            groups[spec["topic" if niche=="lifestyle" else "sport"]].append((targets,week["metrics"]["averageViewPercentage"]))
    weights = {}
    lines = ["# First-week performance", "Only 7–8 day snapshots count. Suppressed geography is excluded."]
    baseline = median([n for rows in groups.values() for n,_ in rows] or [0])
    for sport,rows in groups.items():
        score = median(n for n,_ in rows)
        viewed = median(v for _,v in rows)
        weight = max(.75,min(1.25,score/baseline)) if len(rows)>=8 and baseline else 1
        weights[sport] = round(weight,3)
        lines.append(f"- {sport} (n={len(rows)}) median target engaged views {score}, viewed {viewed}%, weight {weight:.2f}")
    with lock(home):
        save(folder/"topic_weights.json",weights)
        (folder/"learnings.md").write_text("\n\n".join(lines),encoding="utf-8")
    return lines

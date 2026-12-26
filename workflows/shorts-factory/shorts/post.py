"""Offline, reviewable posting materials for every Shorts renderer."""
import re
from workflows.core.files import digest, read_json, save
from workflows.core.media import binary, probe, run

FILES = ["thumbnail.jpg", "publishing.md", "post.json"]
LIFESTYLE = {
    "snooze": ("alarm clock", "snooze button", "morning routine"),
    "focus-mode": ("focus mode", "procrastination", "work from home"),
    "free-shipping": ("free shipping", "online shopping", "shopping humor"),
    "group-chat": ("group chat", "texting", "making plans"),
    "free-trial": ("free trial", "subscriptions", "auto renewal"),
}


def unique(values):
    seen = set()
    for value in values:
        key = value.strip().casefold()
        if key and key not in seen:
            seen.add(key)
            yield value.strip()


def copy_for(spec):
    niche = spec.get("niche")
    first = spec["beats"][0]
    title = re.sub(r"\s*#shorts\b", "", spec["title"], flags=re.I).strip() or spec["title"]
    body = spec["description"].strip()
    comment = None
    if niche == "free-checking":
        category = "27"
        titles = ["How One ATM Withdrawal Can Trigger Two Fees", title,
                  "Three Checks Before You Accept an ATM Fee"]
        tags = ["ATM fees", "free checking", "out of network ATM", "checking account",
                "bank fees", "US banking", "financial literacy", "animated skit"]
        hashtags = ["#ATMFees", "#FreeChecking", "#Shorts"]
        comment = ("Dex just hit “start free trial” and tossed his calendar. What could possibly go wrong? "
                   "Next up, Mr. Fee discovers auto-renewal.")
    else:
        if niche == "football-speed":
            category = "17"
            series = "Football speed"
            tags = ["Lionel Messi", "Cristiano Ronaldo", "football", "soccer", "dribbling", "acceleration"]
            hashtags = ["#Messi", "#Ronaldo", "#Shorts"]
            if first["action"] == "ronaldo":
                hashtags = ["#CristianoRonaldo", "#FootballFacts", "#Shorts"]
                tags = ["Cristiano Ronaldo", "football", "sprint speed", "heading", "stickman animation", "Lionel Messi"]
        elif niche == "stickman":
            category = "23"
            series = "Stickman"
            tags = ["stickman animation", "stick figure", "animated skit", "visual comedy"]
            hashtags = ["#Stickman", "#Animation", "#Shorts"]
        elif niche == "lifestyle":
            category = "23"
            keywords = LIFESTYLE[spec["topic"]]
            series = "Pocket Drama"
            tags = [*keywords, "everyday comedy", "relatable humor", "animated comedy", series]
            hashtags = ["#"+keywords[0].title().replace(" ",""), "#AnimatedComedy", "#Shorts"]
        elif niche == "prime-debate":
            category = "17"
            series = "Legends in Motion"
            tags = ["LeBron James","Michael Jordan","basketball","1v1","basketball animation",series]
            hashtags = ["#LeBronJames","#MichaelJordan","#Basketball","#Shorts"]
            comment = "Ten all. You get one possession. Who gets the ball, and what move wins it?"
        elif first["action"] in ("duel", "street01", "street02"):
            category = "17"
            series = "Honor Duels"
            tags = [series,"car soccer","gaming comedy","esports skit","animated sports","sports comedy"]
            hashtags = ["#HonorDuels","#CarSoccer","#Shorts"]
        else:
            category = "17"
            sport = spec["sport"].replace("-"," ")
            series = "Night League"
            tags = [sport, sport+" comedy", sport+" animation", "sports comedy", series,
                    "what if" if spec["format"]=="what-if" else "sports skit"]
            hashtags = ["#"+sport.title().replace(" ",""),"#SportsComedy","#Shorts"]
        hook = first["line"].strip()
        titles = [title,hook,f"{hook} | {series}",f"{title} | {series}",f"{series} | {first['label']}"]
    titles = list(unique(s for s in titles if len(s)<=70 and "<" not in s and ">" not in s))[:3]
    hashtags = [tag for tag in hashtags if tag.casefold() not in (body+" "+titles[0]).casefold().split()]
    if hashtags:
        body += "\n\n"+" ".join(hashtags)
    snippet = dict(title=titles[0], description=body, tags=list(unique([*tags,"Shorts"])),
                   categoryId=category, defaultLanguage="en", defaultAudioLanguage="en")
    return dict(snippet=snippet, title_options=titles, pinned_comment=comment)


def markdown(post):
    s = post["snippet"]
    lines = ["# YouTube Short", "", "![Thumbnail](thumbnail.jpg)", "",
             "## Post title", "", s["title"], "", "## Description", "",
             s["description"].replace("\n","  \n"), "", "## Tags", "", ", ".join(s["tags"])]
    if len(post["title_options"])>1:
        lines += ["", "## Alternative titles", ""]+["- "+t for t in post["title_options"][1:]]
    if post["pinned_comment"]:
        lines += ["", "## Pinned comment", "", post["pinned_comment"]]
    return "\n".join(lines)+"\n"


def generate(job, spec):
    """Keep existing artist-designed portrait covers. Otherwise select a frame from the cut."""
    out = job/"out"
    thumb = out/"thumbnail.jpg"
    if spec.get("niche")!="free-checking":
        source = ["-i",out/"cover.png"]
        frame_time = None
    else:
        # The finished checking cut includes a dedicated caption-free reveal.
        frame_time = 31 if spec["beats"][-1]["action"]=="saved" else 0.4
        source = ["-ss",str(frame_time),"-i",out/"final.mp4"]
    run([binary("ffmpeg"),"-v","error","-y",*source,"-frames:v","1","-q:v","2",thumb])
    post = copy_for(spec)
    post["thumbnail"] = dict(file=thumb.name,sha256=digest(thumb),frame_seconds=frame_time)
    save(out/"post.json",post)
    (out/"publishing.md").write_text(markdown(post),encoding="utf8")


def checks(job, spec):
    out = job/"out"
    data = read_json(out/"post.json")
    meta = data["snippet"]
    thumb = out/"thumbnail.jpg"
    image = probe(thumb)["streams"][0]
    tags = meta["tags"]
    return dict(
        thumbnail=image["codec_name"]=="mjpeg" and image["width"]>=1080
                  and image["width"]*16==image["height"]*9
                  and digest(thumb)==data["thumbnail"]["sha256"],
        post_title=0<len(meta["title"])<=70 and meta["title"]==data["title_options"][0],
        post_description=bool(spec["description"].strip()) and meta["description"].startswith(spec["description"].strip()),
        post_tags=bool(tags) and tags==list(unique(tags)) and len(", ".join(tags))<=450,
        post_copy=all(data[k]==v for k,v in copy_for(spec).items())
                  and (out/"publishing.md").read_text(encoding="utf8")==markdown(data))

"""Sourced sports explainer. Only the reviewed episode may use this route."""
from workflows.core.files import read_json
from pathlib import Path

BASE = Path(__file__).resolve().parents[1]
CONFIG = BASE / "football-speed.json"


def pitch_script():
    """Keep facts and VO fixed while changing the staging of the drills."""
    script = read_json(BASE / "briefs/football-speed.json")
    shots = [
        ("Why Messi feels faster than Ronaldo", "Track a dribble past a defender on a sunset pitch."),
        ("34 km/h • FIFA World Cup", "Follow a full sprint past the stands. Show the FIFA speed as a headline."),
        ("Joint fastest", "The runners sprint together across the finish line."),
        ("Add a defender", "The dribbler slows and faces a defender."),
        ("Acceleration", "Sell a feint and race past the defender with the ball."),
        ("Too late", "Replay the move as the defender turns to chase."),
        ("Low center of gravity", "Bend the knees and shift weight over the ball."),
        ("Close control", "Cut in to the boots tapping the rolling ball."),
        ("Left. Right. Gone.", "Change direction with the ball, then take off."),
        ("Top speed", "Sprint in open space with a trailing runner."),
        ("Speed with the ball", "Dribble between defenders and escape into space."),
        ("Sprint • Start • Control", "Sprint into the box, plant and shoot into the goal."),
        ("Messi or Ronaldo?", "Celebrate on the pitch as confetti falls."),
    ]
    for beat,(label,visual) in zip(script["beats"],shots,strict=True):
        beat.update(label=label, visual=visual)
    script["beats"][0]["action"]="kickoff"
    return script


def tunnel_script():
    """Keep the sourced commentary while staging a new illustrated match."""
    script = read_json(BASE / "briefs/football-drills.json")
    shots = [
        "The doors swing open. Number seven grins and opens his arms.",
        "Follow the red sprinter from his first stride to full speed under floodlights.",
        "Speed readout and tracking freeze with a moving camera.",
        "Watch a cross arrive and a black and white forward rise above a marker.",
        "Slow replay with a ball contact line at the apex.",
        "A gold shirt volleys home and celebrates.",
        "A compact turquoise dribbler faces a confident defender.",
        "The defender reaches the wrong way and loses his balance.",
        "Accelerate away as the marker scrambles to catch up.",
        "Turn around the training cones from a low stance.",
        "Track the ball and touches at boot height.",
        "Cut from the sprint to quick steps and a finish.",
        "Return to the tunnel for a side-by-side vote.",
    ]
    labels = [
        script["title"], "FIFA World Cup • 34 km/h", "Portugal v Spain • TRACAB",
        "The header • Explosive power", "Juventus • Reported 2.56 m",
        "Al Nassr • Still scoring", "The defender • You've got this…",
        "The feint • Wrong way!", "Acceleration • Quick first steps",
        "Sharp turns • Low center of gravity", "Close control • Watch the touches",
        "What matters more?", "Who's faster? Messi or Ronaldo?",
    ]
    for beat, visual, label in zip(script["beats"], shots, labels, strict=True):
        beat.update(visual=visual, label=label.replace(" • ", " "))
    script["beats"][0]["action"] = "tunnel"
    script["description"] = script["description"].replace("Original stickman drills", "Illustrated football drills")
    return script


def ronaldo_script():
    script = read_json(BASE / "briefs/football-drills.json")
    script["title"] = "How Fast Is Cristiano Ronaldo, Really?"
    script["angle"] = "Follow Ronaldo's sprint and aerial power before comparing close control."
    script["description"] = (
        "How fast was Cristiano Ronaldo against Spain? Follow his World Cup sprint, "
        "his header against Sampdoria and a close-control drill. Illustrated action.\n\n"
        "World Cup tracking\n" + script["claims"][1]["source"] +
        "\n\nReported header height\n" + script["claims"][3]["source"])
    script["beats"] = read_json(BASE / "briefs/ronaldo-speed.json")
    return script


def validate_episode(spec,config):
    pitch = spec.get("beats") and spec["beats"][0].get("action")=="kickoff"
    if spec.get("beats") and spec["beats"][0].get("action") == "ronaldo":
        script = ronaldo_script()
    elif spec.get("beats") and spec["beats"][0].get("action") == "tunnel":
        script = tunnel_script()
    elif pitch and any(b.get("action") == "header" for b in spec["beats"]):
        script = read_json(BASE / "briefs/football-drills.json")
    else:
        script = pitch_script() if pitch else read_json(BASE / "briefs/football-speed.json")
    if config != read_json(CONFIG) or config["voice"] != "local" or not script["claims"]:
        raise ValueError("Use the sourced football episode and its offline settings.")
    original = script == spec
    cursor = count = 0
    for i,b in enumerate(script["beats"]):
        if len(b["label"].split()) > 6 or not 2 <= b["seconds"] <= 5:
            raise ValueError("Check label length and beat duration.")
        count += len(b["line"].split())
        b.update(id=f"beat-{i+1:02}",start_s=cursor,end_s=cursor+b["seconds"])
        cursor = b["end_s"]
    if not 45 <= cursor <= 55 or not 130 <= count <= 150 or not (original or script == spec):
        raise ValueError("Only the sourced football-speed brief can use this profile.")
    spec.update(script)
    return spec


def script_table(spec):
    lines = ["# "+spec["title"], "", "| Time | Spoken line | On-screen text | Visual idea |",
             "|---|---|---|---|"]
    for b in spec["beats"]:
        lines.append(f"| 0:{b['start_s']:02d}–0:{b['end_s']:02d} | {b['line']} | {b['label']} | {b['visual']} |")
    hashtags = "#CristianoRonaldo #FootballFacts #Shorts" if spec["beats"][0]["action"] == "ronaldo" else "#Messi #Ronaldo #Shorts"
    lines.extend(["", hashtags, "", "## Sources", ""])
    for row in spec["claims"]:
        lines.append(f"- {row['claim']} [Source]({row['source']})")
    return "\n".join(lines)+"\n"


def soundtrack(rate, samples, *, pitch=False, drills=False, tunnel=False, ronaldo=False):
    """Original halftime groove and contact sounds at the demonstration cues."""
    import numpy as np
    audio = np.zeros(samples)
    rng = np.random.default_rng(34)
    def hit(at, frequency, volume, decay, drop=0, noise=0):
        start = round(rate * at)
        clip = audio[start:start+int(.45*rate)]
        t = np.arange(len(clip))/rate
        phase = 2*np.pi*(frequency*t + drop*(1-np.exp(-28*t))/28)
        sound = np.sin(phase) + .23*np.sin(2*phase) + noise*rng.standard_normal(len(t))
        clip += volume * sound * np.minimum(1,t*500) * np.exp(-decay*t) * np.minimum(1,(.45-t)*40)
    for n in range(108):
        t = n*.5
        if (22 <= t < 23.5 if ronaldo else 18.5 <= t < 20) or t >= 51:
            continue
        if n%4 in (0,3):
            hit(t,56,.068,15,112)
        if n%4==2:
            hit(t,182,.014,29,65,1.1)
        hit(t+.25,4500,.003,65,0,2)
        root = [110,87.31,130.81,98][n//8%4]
        hit(t+.01,root,.031,7)
        if n%4 in (1,3):
            hit(t+.25,root*(3 if n%4==1 else 4),.012,12)
    if ronaldo:
        for start,stop,period in [(.27,1.3,.48),(3.45,8,.307),(12.2,16,.307),
                                  (34.3,36.8,.59),(40.6,42,.37),(42.285,46,.57),
                                  (46.16,51,.307)]:
            for t in np.arange(start,stop,period):
                hit(t,120,.055,29,92,.24)
        for t in (17.78,18.26,18.74,18.88,22.15,24.68,32.65,33.13,39.9,40.38):
            hit(t,105,.093,21,126,.23)
        for t,f in [(.7,523),(.85,659),(3,523),(7,784),(8,1046),(22.15,659),
                    (22.3,784),(27,392),(33.13,523),(33.29,659),(33.45,784),
                    (40.5,392),(46,523),(48.5,784),(51,1046)]:
            hit(t,f,.037,10)
        return audio
    if drills:
        if tunnel:
            for start,stop,period in [(3.5,8,.308),(8.45,10.4,.61),(24.28,26.8,.59),
                                      (30.8,32,.37),(32.58,36,.298),(36.475,40,.95),
                                      (40.285,45,.57),(45,46.45,.308),(46.8,47.76,.298)]:
                for t in np.arange(start,stop,period):
                    hit(t,120,.056,29,92,.24)
            for t in (.52,12.8,13.26,13.74,13.88,17.15,19.68,22.65,23.13,29.9,30.38,48.63,49.11):
                hit(t,105,.095,21,126,.23)
            for t,f in [(1,523),(1.15,659),(3,523),(8,784),(17.15,659),(17.3,784),(30.5,392),(49.1,523),(49.23,659),(49.36,784),(49.49,1046)]:
                hit(t,f,.037,10)
            return audio
        for start,stop,period in [(.209,3,147/450),(3.6,8,.26),(8,11,.275),
                                  (20.2,22,.24),(24.2,26,.46),(31,32,.245),
                                  (33.4,36,.54),(36.475,40,.95),(40.507,45,.57),(45.3,47.8,.37)]:
            for t in np.arange(start,stop,period):
                hit(t,129,.052,29,92,.24)
        for t in (12.8,13.26,13.72,13.88,17.15,19.8,22.656,23.144,29.88,30.47,33.05,48.32,48.93):
            hit(t,105,.093,21,126,.23)
        for t,f in [(3,523),(8,784),(17.15,659),(17.3,784),(30.5,392),(49,523),(49.13,659),(49.26,784),(49.39,1046)]:
            hit(t,f,.037,10)
        return audio
    for t in (3,4.52,13.95,19.42,20.32,23.12,28.4,30.56,32.8,34.76,35.7,36.71,40.45,43.52,44.62):
        hit(t,116,.084,23,139,.12)
    for t,f in [(1,523),(4.58,784),(8,659),(8.19,784),(47.8,523),(48.4,659),(49.4,784),(51,1046)]:
        hit(t,f,.034,11)
    if pitch:
        for start,stop,period in [(.209,3,147/450),(30.507,34,.57),(42.177,46,147/532)]:
            for t in np.arange(start,stop,period):
                hit(t,129,.049,29,92,.24)
        for t in [26.475,27.425,28.375,29.325,34,34.82,35.64,49.32,49.93]:
            hit(t,112,.087,21,122,.22)
        for t in [3,8,38]:
            for n in range(15):
                hit(t+.25*n,88,.022,33,71,.58)
        for t,f in [(50,523),(50.12,659),(50.24,784),(50.36,1046)]:
            hit(t,f,.038,8)
    return audio

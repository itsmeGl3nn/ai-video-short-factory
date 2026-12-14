"""Render the two approved lessons and prove the one-second revision offline."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw
from . import personal as factory
from .media import font, probe
from .reels import digest, read_json, save


def candle(path):
    image=Image.new("RGB",(920,420),"#10191e")
    d=ImageDraw.Draw(image)
    def label(x,y,s,color="#eff5f2"):
        d.text((x,y),s,fill=color,font=font(30,True))
    d.line((214,60,214,366),fill="#80edc5",width=8)
    d.rectangle((170,120,258,205),fill="#80edc5")
    for y,length,caption in ((60,350,"High"),(120,350,"Close  124"),(205,350,"Open  122"),(366,350,"Low  118")):
        d.line((260,y,length,y),fill="#839397",width=2)
        label(365,y-20,caption)
    d.line((90,282,654,282),fill="#f4c979",width=3)
    label(665,264,"Level  120","#f4c979")
    label(36,7,"Illustrative candle")
    image.save(path)


def specs(folder):
    common=dict(audience="beginner chart readers",tone="practical",length=18)
    points=[108,101,116,109,122]
    a=dict(**common,topic="How to spot a higher low",cta="Mark the two dips",scenes=[
        dict(id="question",title="Which dip is higher?",text="Compare each peak with the previous peak. Do the same for the dips.",
             points=points,chapter="YOUR TURN",chartTitle="Compare the dips",pose="think",pause=1.0),
        dict(id="reveal",title="The second dip is higher",text="This dip is higher too. That's a higher low, or HL. A series of higher highs and higher lows is an uptrend.",
             points=points,pin=[18,109,"Higher low","below"],chartTitle="The second dip",pose="point"),
        dict(id="cta",title="Mark the two dips",text="Now put a dot at the bottom of each clear dip.",
             points=points,chartTitle="Try it on your chart",pose="review")])
    candle(folder/"wick.png")
    b=dict(**common,topic="Why a candle has a wick",cta="Trace the wick to the low",scenes=[
        dict(id="body",title="The body records open and close",text="The candle body runs from the opening to the closing price. Green means it closed higher. Red means it closed lower.",
             image="wick.png",chapter="CANDLE ANATOMY",chartTitle="Body and wick",pose="explain"),
        dict(id="excursion",title="Price went lower before the close",text="The lower wick dips below 120. But the candle finishes back above the line, at 124.",
             image="wick.png",chapter="CANDLE ANATOMY",chartTitle="Wick below 120",mark=[214/920,324/420],pose="point")])
    return a,b


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("prefix")
    prefix=parser.parse_args().prefix
    with TemporaryDirectory() as tmp:
        base=Path(tmp)
        for name,spec in zip(("higher-low","wick"),specs(base)):
            job=factory.create(factory.HOME,f"{prefix}-{name}",spec,base)
            state=factory.preview(job)
            assert state["stage"]=="awaiting_approval",state
            print("Private preview:",job,flush=True)
        job=factory.HOME/(prefix+"-higher-low")
        factory.hold(job,"question",1)
        state=factory.preview(job)
        assert state["stage"]=="awaiting_approval" and not state["approvals"]
        old,new=job/"r001",job/"r002"
        for layout,file in factory.LAYOUT.items():
            def frames(folder):
                stream=next(s for s in probe(folder/file)["streams"] if s["codec_type"]=="video")
                return int(stream["nb_frames"])
            assert frames(new)-frames(old)==30, layout
        for a,b in zip(read_json(old/"brief.json")["scenes"],read_json(new/"brief.json")["scenes"]):
            assert digest(old/a["audio"])==digest(new/b["audio"])
        assert state["usage"]["paidVoiceCalls"]==0
        print("Verified both revisions, both layouts, original voice files, and zero paid narration calls.")


if __name__=="__main__": main()

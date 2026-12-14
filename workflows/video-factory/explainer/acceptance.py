"""Offline acceptance run using two different briefs and existing G-Edge recordings."""
import argparse
from pathlib import Path
from tempfile import TemporaryDirectory
from PIL import Image, ImageDraw
from .reels import ROOT, JOBS, prepare, read_json, lock
from .media import render, font


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("prefix",help="Use a new ID for a new run.")
    prefix=parser.parse_args().prefix
    with TemporaryDirectory() as temp:
        base=Path(temp)
        chart=Image.new("RGB",(840,580),"#19344d")
        d=ImageDraw.Draw(chart)
        d.text((40,30),"ILLUSTRATIVE  /  THREE CANDLES",font=font(28,True),fill="#89efcf")
        for x,top,hi,lo,bottom in [(170,340,370,440,490),(370,170,185,385,413),(570,92,120,202,245)]:
            d.line((x,top,x,bottom),fill="#85ebcc",width=6)
            d.rectangle((x-36,hi,x+36,lo),fill="#85ebcc")
        for y,label in ((340,"100"),(245,"103")):
            d.line((90,y,666,y),fill="#e4c692",width=2)
            d.text((678,y-16),label,font=font(30,True),fill="white")
        chart.save(base/"chart.png")
        lines=read_json(ROOT/"assets/projects/video/fvg-trading-teacher/script.json")
        a=dict(prompt="Use the attached three-candle chart for a short fair value gap quiz.",
               title="Spot the fair value gap",post="Compare the first candle’s high with the third candle’s low. Can you see the gap?",
               scenes=[dict(title=t,text=lines[i]["text"],image="chart.png",audio=str(ROOT/f"assets/projects/video/fvg-trading-teacher/audio/{i+1}.mp3"),**extra)
                       for i,t,extra in [(0,"Can you spot the gap?",{}),(1,"First candle’s high",{"mark":[170/840,340/580]}),
                                         (2,"Third candle’s low",{"mark":[570/840,245/580]}),(3,"Find the space between",{"pause":1.3}),
                                         (4,"Between 100 and 103",{"mark":[0.5,292/580]}),(5,"The wicks never overlap",{}),(6,"A bullish fair value gap",{})]])
        b=dict(prompt="Explain higher highs and higher lows in a short example.",title="Reading an uptrend",
               post="Compare each peak and dip with the one before it.",
               scenes=[dict(title=t,text=txt,points=[3,7,4,9,6,11],highlight=h,
                            audio=str(ROOT/f"assets/projects/video/g-edge/english/assets/audio/lines/{clip}_gedge.mp3")) for t,txt,h,clip in [
                   ("Compare the turning points","Compare each peak with the previous peak. Do the same for the dips.",3,"s04_l01"),
                   ("A higher high","This peak is above the last one. That’s a higher high, or HH.",3,"s04_l02"),
                   ("A higher low","This dip is higher too. That’s a higher low, or HL. A series of higher highs and higher lows is an uptrend.",4,"s04_l03")]])
        for suffix,spec in [("chart",a),("topic",b)]:
            job=prepare(JOBS,prefix+"-"+suffix,spec,base,True)
            with lock(job): render(job)
            print(job/"video.mp4")


if __name__=="__main__": main()

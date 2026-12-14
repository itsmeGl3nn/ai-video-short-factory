"""A new chart lesson using the project's recorded FVG narration and signed-off closing."""
from .reels import ROOT,JOBS,prepare,read_json,lock
from .media import render
import argparse

def brief():
    cues=read_json(ROOT/"assets/projects/video/fvg-trading-teacher/script.json")
    titles=["Can you spot the gap?","Find the first high","Find the third low","Where is the gap?","Reveal the gap","Compare the wicks","A bullish fair value gap","First candle’s high","Third candle’s low"]
    bars=[[97,100,96,99],[99,105,98,104],[104,107,103,106]]
    scenes=[]
    for i,c in enumerate(cues):
        cue=dict(text=c["text"],audio=str(ROOT/f"assets/projects/video/fvg-trading-teacher/audio/{i+1}.mp3"),bars=bars,title=titles[i],chartTitle="Three candles",chapter=("YOUR TURN" if i==3 else "FAIR VALUE GAP"),pose=("think" if i==3 else "welcome" if i==0 else "point"),grow=i==0,pause=2.6 if i==3 else .18)
        if i>=4: cue["zone"]=[100,103]
        if i in (1,7): cue["pin"]=[0,100,"High  100","above"]
        if i in (2,8): cue["pin"]=[2,103,"Low  103","below"]
        scenes.append(cue)
    scenes.append(dict(title="Follow for more!",chapter="G-EDGE   /   CHART LESSONS",chartTitle="Bullish fair value gap",text="Want more videos like this? Follow for more!",audio=str(ROOT/"assets/projects/video/g-edge/english/assets/audio/lines/closing_gedge.mp3"),bars=bars,zone=[100,103],closing=True))
    return dict(title="Spot a bullish fair value gap",prompt="Explain a bullish fair value gap using three candles.",post="Compare the first high and third low. Where would you draw the box?",scenes=scenes)

if __name__=="__main__":
    p=argparse.ArgumentParser(); p.add_argument("id"); args=p.parse_args()
    job=prepare(JOBS,args.id,brief(),ROOT,True)
    with lock(job): print(render(job))

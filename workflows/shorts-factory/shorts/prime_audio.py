"""Original, reproducible arena effects and half-time bass groove for the 25s cut."""
import numpy as np


def courtside(rate):
    rng = np.random.default_rng(23)
    fx = np.zeros(25 * rate)
    tau = np.pi * 2

    def play(start, sound):
        lo = round(start * rate)
        n = min(len(sound), len(fx)-lo)
        fx[lo:lo+n] += sound[:n]

    t = np.arange(rate // 2) / rate
    for beat in range(50):
        if 36 <= beat < 38:
            continue
        when = beat * .5
        root = (65.41, 77.78, 58.27, 49)[beat // 4 % 4]
        if beat % 4 in (0, 3):
            tone = np.sin(tau*root*t) + .42*np.sin(tau*root*2*t)
            play(when, .052*tone*np.exp(-6*t)*np.minimum(1, t*90))
        if beat % 2 == 0:
            play(when, .078*np.sin(tau*(50*t-1.7*np.exp(-55*t)))*np.exp(-16*t))
        else:
            clap = rng.normal(0, 1, len(t))
            play(when, .017*(clap-np.roll(clap, 1))*np.exp(-33*t))
        for off in (.25,.375) if beat%4==3 else (.25,):
            h = rng.normal(0, 1, len(t))
            play(when+off,.008*(h-np.roll(h,1))*np.exp(-80*t))
    for start, speed, count in [(3,1.25,4),(6,1.75,5),(11,1.2,2)]:
        for k in range(count):
            hit = np.sin(tau*(103*t-22*t*t))+.32*np.sin(tau*231*t)
            hit += .5*rng.normal(0,1,len(t))*np.exp(-62*t)
            play(start+(k+.5)/speed,.158*hit*np.exp(-19*t))
    for start in [0,2.73,5.72,8.76,10.74,13.74,16.72,18.72,21.72]:
        air = np.convolve(rng.normal(0,1,len(t)),np.ones(33)/33,'same')
        play(start,.26*air*np.sin(t*tau)**5)
    for start in (6.52,7.26,12.82,14.34):
        play(start,.038*np.sin(tau*(975*t+440*t*t+1.3*np.sin(t*52)))*np.exp(-((t-.083)/.053)**2))
    for start in (10.09,17.89):
        noise = rng.normal(0,1,len(t))
        play(start,.043*noise*np.exp(-((t-.093)/.076)**2))
        play(start+.27,.059*np.sin(tau*784*t)*np.exp(-7*t))
        play(start+.39,.059*np.sin(tau*1046.5*t)*np.exp(-8*t))
        roar = rng.normal(0,1,rate*2)
        roar = np.convolve(roar,np.ones(16)/16,'same')
        play(start,.077*roar*np.sin(np.linspace(0,np.pi,len(roar)))**1.5)
    play(10.04,.16*np.sin(tau*153*t)*np.exp(-12*t)+.074*np.sin(tau*682*t)*np.exp(-9*t))
    fx[-rate//4:] *= np.linspace(1,0,rate//4)
    return fx


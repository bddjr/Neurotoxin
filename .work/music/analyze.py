import numpy as np
from pathlib import Path
import subprocess


def pcm(fn, rate=48000, channels=1):
    data = subprocess.check_output([
        "ffmpeg", "-v", "error", "-i", str(fn), "-vn", "-ac", str(channels),
        "-ar", str(rate), "-f", "f32le", "pipe:1"
    ])
    return np.frombuffer(data, np.float32).reshape(-1, channels).squeeze()


def db(rms):
    return 20*np.log10(np.maximum(rms, 1E-10))


def compare():
    a = pcm(next(Path(".").glob("*.mp3")), channels=2)
    b = pcm(next(Path(".").glob("*.mp4")), channels=2)
    print("Decoded frames", len(a), len(b))
    for data in [a, b]:
        print("Track", len(data) / 48000)
        for level in [-90,-70,-55,-35,-10]:
            inds = np.flatnonzero(np.max(np.abs(data), axis=1)>10**(level/20))
            print(f"{level}dB: {inds[0]/48000:.5f}s..{inds[-1]/48000:.5f}s")
    n = min(len(a),len(b))
    for i in range(0,n-48000,48000*10):
        x, y = a[i:i+480000],b[i:i+480000]
        m = min(len(x),len(y))
        r = []
        for c in range(2):
            p,q=x[:m,c],y[:m,c]
            cross = np.fft.irfft(np.fft.rfft(p)*np.fft.rfft(q).conj())
            lag = np.argmax(cross)
            if lag>m//2:
                lag -= m
            corr = np.dot(p,q)/np.sqrt(np.dot(p,p)*np.dot(q,q))
            r.append(f"{lag} samples corr {corr:.6f}")
        print(f"{i/48000:.1f}:"+' '.join(r))


def features():
    rate = 24000
    x = pcm(next(Path(".").glob("*.mp3")), rate=rate)
    win = 1024
    dt = 48
    spec = np.lib.stride_tricks.sliding_window_view(np.pad(x, (win//2,win//2)), win)[::dt]
    bands = np.array([0,85,200,700,2200,5000,11000])
    idx = np.searchsorted(np.fft.rfftfreq(win,1/rate),bands)
    env = np.zeros((len(spec),len(idx)-1))
    flux = np.zeros_like(env)
    for i in range(0,len(spec),1000):
        y = spec[max(i-4,0):i+1000]
        v = np.abs(np.fft.rfft(y*np.hanning(win)))/win*2.31
        z = np.logical_or(v<=0, v>0)
        log = np.log1p(200*v)
        dv = np.maximum(log[4:]-log[:-4],0)
        for j, (a,b) in enumerate(zip(idx[:-1],idx[1:])):
            env[max(i-4,0):i+1000,j] = np.linalg.norm(v[:,a:b],axis=1)
            flux[max(i,4):i+1000,j] = np.mean(dv[:,a:b],axis=1)
    return np.arange(len(env))*dt/rate,env,flux


def bpm(t,env,flux):
    s = flux / np.mean(flux,axis=0)
    s = s.sum(axis=1)
    ac = np.fft.irfft(np.abs(np.fft.rfft(s - np.mean(s),2**18))**2)
    peaks = [i for i in range(50,4000) if ac[i]>max(ac[i-1],ac[i+1])]
    print("Autocorr", [(round(i*.002,4),round(60/(.002*i),3),round(float(ac[i]/ac[0]),2)) for i in sorted(peaks,key=lambda i:-ac[i])[:18]])
    tempo = 174
    for a,b in [(0,210),(0,8),(8,30),(30,52),(52,75),(75,99),(99,116),(116,138),(138,149),(149,171),(171,193),(193,210)]:
        x = (t>=a)&(t<b)
        phi = np.exp(1j*2*np.pi*t[x]*tempo/60)
        for power in [1,2]:
            c = (phi**power) @ (np.column_stack((flux[x],s[x])))/np.sum(np.column_stack((flux[x],s[x])),axis=0)
            print(f"{a:3.0f}..{b:3.0f} {power}: "+" ".join(f"{p:.3f}({r:.2f})" for p,r in zip(np.angle(c)/(2*np.pi)*60/(power*tempo),np.abs(c))))
    for a,b in [(0,9),(50,63),(96,105),(135,150),(190,210)]:
        x = (t>=a)&(t<b)
        maxima = [i for i in np.flatnonzero(x) if s[i]>7 and s[i]>=max(s[max(i-34,0):i+35])]
        print("Attacks",a,b,' '.join(f"{t[i]:.3f}({s[i]:.0f})" for i in maxima))


if __name__=='__main__':
    compare()
    bpm(*features())

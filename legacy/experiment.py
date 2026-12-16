"""Illustrative spectral-response experiment. No video, microphone, network or camera input."""
import csv
from pathlib import Path
import numpy as np
ROOT=Path(__file__).resolve().parent
DRAWS=100
SEED=1626
FREQ=(np.arange(32)*4+2.5)*16000/512
DESIGNS={"A+A":(450.,450.),"B+B":(1450.,1450.),"A+B":(450.,1450.),"Mid+Mid":(float(np.sqrt(450*1450)),)*2,"Wide+Wide":(float(np.sqrt(450*1450)),)*2,"Flat+Flat":(0.,0.)}
CONDITIONS={"Stable":(0.,0.15),"Remounted":(0.25,0.15),"Noisy":(0.25,0.50)}
def unit(x):
    return x/(np.linalg.norm(x,axis=-1,keepdims=True)+1e-12)

def score(signal,centres,shift,noise,drift,err,q=3,match=False):
    channels=[]
    for j,c in enumerate(centres):
        if c:
            f0=c*(1+shift*drift[...,j,None,None])
            response=(1+(q*(FREQ/f0-f0/FREQ))**2)**(-.5)
        else:
            response=np.ones_like(FREQ)
        channels.append(signal*response)
    clean=np.stack(channels,axis=2)
    if match:
        # Ideal level matching, per clip and across both channels, prior to noise.
        clean=0.4*clean/np.sqrt((clean**2).mean((2,3,4),keepdims=True))
    y=np.maximum(0,clean+noise*err)
    x=unit(np.log1p(5*y).reshape(4,10,-1))
    # Each item is tested against 10 centroids, each built only from the other voices.
    models=unit((x.sum(axis=0,keepdims=True)-x)/3)
    sim=np.einsum("vif,vjf->vij",x,models)
    pred=sim.argmax(-1)
    return pred==np.arange(10)

def main():
    raw=np.load(ROOT/"synthetic.npz",allow_pickle=False)
    signal=raw["amp"]
    assert signal.shape==(4,10,16,32) and np.isfinite(signal).all()
    assert np.allclose(np.mean(signal**2,axis=(-2,-1)),1)
    rng=np.random.default_rng(SEED)
    out=[]; metrics={}
    for _ in range(DRAWS):
        drift=rng.uniform(-1,1,(4,10,2))
        err=rng.standard_normal((4,10,2,16,32))
        for label,(shift,noise) in CONDITIONS.items():
            for name,c in DESIGNS.items():
                for mode in ("Peak","RMS"):
                    hit=score(signal,c,shift,noise,drift,err,q=1 if name=="Wide+Wide" else 3,match=mode=="RMS")
                    metrics.setdefault((mode,label,name),[]).append(hit)
    for (mode,label,name),data in metrics.items():
        a=np.array(data)
        out.append([mode,label,name,round(a.mean()*100,3),*[round(v*100,3) for v in a.mean(axis=(0,2))]])
    with open(ROOT/"results.csv","w",newline="",encoding="utf-8") as f:
        wr=csv.writer(f,lineterminator="\n")
        wr.writerow(["gain","scenario","channels","mean_percent",*raw["voices"]])
        wr.writerows(out)
    print((ROOT/"results.csv").read_text())
if __name__=="__main__":
    main()

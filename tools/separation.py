"""How often does the swap gate admit a pair as the two responses converge?"""
from pathlib import Path
import sys,csv
import numpy as np
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wrapperlab.bench import fingerprint
from wrapperlab.settings import PROBES,ROOT


def sweep():
    # Isolate only the three pilot amplitudes. No pixels, waveform, noise or classifier.
    offsets=np.random.default_rng(713).uniform(-1,1,(1000,2,2))
    for drift in (.03,.18):
        for centre in [360,400,450,500,550,600,700,800,1000,1200,1370]:
            fc=(1+drift*offsets)*[360,centre]
            ratio=PROBES/fc[...,None]
            gains=.16+.84/np.sqrt(1+(2.4*(ratio-1/ratio))**2)
            def rate(swapped):
                scores=np.array([fingerprint(a,b[::-1] if swapped else b) for a,b in gains])
                accept=(scores[:,0]>=.93)&(scores[:,2]>=.08)
                return round(100*accept.mean(),2),round(float(np.median(scores[:,2])),5)
            true,delta=rate(True)
            false,_=rate(False)
            yield [drift,centre,true,false,delta]


if __name__=='__main__':
    with (ROOT/'examples'/'separation.csv').open('w',newline='') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['max_drift','second_peak_hz','swap_accepted_percent','locked_accepted_percent','median_swap_delta'])
        w.writerows(sweep())

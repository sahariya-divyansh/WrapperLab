"""Synthetic forward model for software testing only. No real film parameters."""
import subprocess
from pathlib import Path
import numpy as np
from .bench import CENTRES, X
from .settings import RATE, PREFIX, LENGTH, ROOT, COMMANDS, OTHER, VOICES, pilot


def corpus():
    with np.load(ROOT/"examples"/"flite.npz",allow_pickle=False) as z:
        if list(z["voices"])!=VOICES or list(z["words"])!=COMMANDS+OTHER:
            raise ValueError("Fixture order changed")
        data=z["data"].astype(float)
    if data.shape!=(4,14,RATE):
        raise ValueError("Invalid fixture dimensions")
    return data/30000


def waveform(word):
    rms=np.sqrt(np.mean(word**2))
    return np.concatenate((pilot(),word/(rms+1e-8)*0.32))


def vibration(x,centre):
    # Zero-phase magnitude response chosen for a transparent numerical toy.
    f=np.maximum(1,np.fft.rfftfreq(len(x),1/RATE))
    gain=0.16+0.84/np.sqrt(1+(2.4*(f/centre-centre/f))**2)
    return np.fft.irfft(np.fft.rfft(x)*gain,n=len(x))


def render(word,seed,mode="normal"):
    """Create two cropped, quantized views of three moving edges."""
    if mode not in ("normal","shift","weak","locked","common","blank","rigid"):
        raise ValueError(mode)
    rng=np.random.default_rng(seed)
    sound=waveform(word)
    if mode=="blank":
        sound[PREFIX:]=0
    shift=.18 if mode=="shift" else .03
    for order in [(0,1),(1,0)]:
        if mode=="locked":
            order=(0,1)
        centre=np.array([360,1370])*(1+rng.uniform(-shift,shift,2))
        cols=[vibration(sound,centre[i]) for i in order]
        motion=np.column_stack((cols[0],np.zeros(LENGTH),cols[1]))*.58
        if mode=="weak":
            motion[PREFIX:]*=.15
        if mode=="rigid":
            motion*=0
        common=rng.normal(0,.002,size=(LENGTH,1))
        if mode=="common":
            common+=sound[:,None]*.54
        motion+=common+rng.uniform(-.2,.2,(1,3))
        edge=125+81*np.tanh((X-motion[:,:,None])*1.4)
        # One sample per column after a notional eight-row integration.
        edge+=rng.normal(0,.56,edge.shape)
        yield np.rint(np.clip(edge,0,255)).astype(np.uint8)


def save_video(strip,path):
    """FFV1 fixture at a 25 fps playback rate. The nominal capture rate is 4 kHz."""
    buf=np.full((LENGTH,32,96),128,dtype=np.uint8)
    for j,c in enumerate(CENTRES):
        buf[:,12:20,c-4:c+4]=strip[:,j,None,:]
    subprocess.run(["ffmpeg","-nostdin","-v","error","-n","-f","rawvideo","-s","96x32",
                    "-pix_fmt","gray","-r","25","-i","-","-an","-c:v","ffv1","-threads","2",
                    str(Path(path).resolve())],input=buf.tobytes(),check=True,timeout=120)

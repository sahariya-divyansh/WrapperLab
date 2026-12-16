"""Rebuild the synthetic utterance fixtures using FFmpeg compiled with Flite."""
from pathlib import Path
import sys, subprocess
import numpy as np

sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from wrapperlab.settings import VOICES,COMMANDS,OTHER,ROOT,RATE

def utterance(voice,word):
    raw = subprocess.check_output([
        "ffmpeg","-v","error","-f","lavfi","-i",f"flite=text={word}:voice={voice}",
        "-ar",str(RATE),"-f","f32le","-"])
    x = np.frombuffer(raw,dtype="<f4").astype(float)
    env = np.convolve(x*x,np.ones(40),mode="same")
    ids = np.flatnonzero(env>0.0002*env.max())
    x = x[max(0,ids[0]-80):ids[-1]+81]
    if x.size>RATE:
        raise ValueError(f"Utterance too long: {word} {voice}")
    y = np.zeros(RATE)
    start = (RATE-len(x))//2
    y[start:start+len(x)] = x/np.max(abs(x))
    return np.round(y*30000).astype('<i2')

if __name__=='__main__':
    words=COMMANDS+OTHER
    bank=np.array([[utterance(v,w) for w in words] for v in VOICES])
    np.savez_compressed(ROOT/'examples'/'flite.npz',data=bank,voices=VOICES,words=words)
    print("Synthetic fixtures",bank.shape)

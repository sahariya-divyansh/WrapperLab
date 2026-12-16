"""Optional rebuild. Uses only fixed, synthetic words from FFmpeg's Flite filter."""
from pathlib import Path
from subprocess import check_output
import numpy as np
ROOT=Path(__file__).resolve().parent
WORDS="yes no up down left right on off stop go".split()
VOICES="awb kal16 rms slt".split()

def trajectory(word,voice):
    raw=check_output(["ffmpeg","-v","error","-f","lavfi","-i",
        f"flite=text={word}:voice={voice}","-ar","16000","-f","f32le","-"])
    s=np.frombuffer(raw,dtype="<f4").astype(float)
    # Trim synthetic silence using short-time energy and remove length as a feature.
    e=np.convolve(s*s,np.ones(160)/160,mode="same")
    active=np.flatnonzero(e>e.max()*1e-3)
    starts=np.linspace(active[0],active[-1],16).round().astype(int)
    pad=np.pad(s,256)
    windows=np.array([pad[t:t+512] for t in starts])*np.hanning(512)
    # 32 nonoverlapping bands with four Fourier bins each. Remove DC.
    amp=np.abs(np.fft.rfft(windows,axis=1)[:,1:129]).reshape(16,32,4)
    amp=np.sqrt((amp**2).mean(2))
    return amp/np.sqrt((amp**2).mean())

if __name__=="__main__":
    data=np.array([[trajectory(w,v) for w in WORDS] for v in VOICES])
    assert data.shape==(4,10,16,32)
    np.savez_compressed(ROOT/"synthetic.npz",words=WORDS,voices=VOICES,amp=data)
    print("Wrote synthetic.npz with 40 signal summaries.")

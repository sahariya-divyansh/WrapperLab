"""Blind 67 / 89 Hz / blank check on short clips of the two-panel lab target.
Requires FFmpeg and NumPy. No microphone use, audio decoding, waveform export or speech recognition.
"""
from pathlib import Path
import csv,subprocess,sys
import numpy as np
FPS=240
# Downsample for speed. Two 16 x 16 squares about the 1/4 and 3/4 width points.
def decode(path):
    cmd=["ffmpeg","-nostdin","-v","error","-i",str(path),"-map","0:v:0","-an","-sn","-dn",
         "-vf","scale=128:72:flags=area,format=gray","-fps_mode","passthrough",
         "-frames:v","961","-pix_fmt","gray","-f","rawvideo","-"]
    buf=subprocess.check_output(cmd)
    a=np.frombuffer(buf,np.uint8).reshape(-1,72,128)
    if not 360<=len(a)<=960:raise ValueError(f"{path} has {len(a)} frames (or more). Need 360 to 960 captured frames.")
    return a[len(a)//2-120:len(a)//2+120]

def band_scores(tile):
    x=tile.astype(float).reshape(FPS,-1)
    x-=x.mean(axis=0)
    f=np.abs(np.fft.rfft(x*np.hanning(FPS)[:,None],axis=0))**2
    power=f.mean(axis=1)/(FPS**2)
    scores=[]
    for k in (67,89):
        near=np.r_[k-6:k-2,k+3:k+7]
        background=max(float(np.median(power[near])),0.00001)
        scores.append(float(10*np.log10(max(power[k-1:k+2].mean(),1e-10)/background)))
    return np.array(scores)
def label(a):
    paper=band_scores(a[:,28:44,24:40])
    ref=band_scores(a[:,28:44,88:104])
    diff=paper-np.maximum(ref,0.)
    i=int(diff.argmax())
    if ref.max()>=8:guess="unsure"
    elif paper.max()<6:guess="blank"
    elif diff[i]>=8 and diff[i]-diff[1-i]>=4:guess=["67","89"][i]
    else:guess="unsure"
    return guess,*[round(v,2) for v in (*paper,*ref)]
def run(root):
    rows=[]
    if (root/"optical.csv").exists():sys.exit("Rename the previous optical.csv before running again.")
    for n in range(1,19):
        stem=f"trial_{n:02d}"
        paths=[p for p in root.glob(stem+".*") if p.suffix.lower() in {".mp4",".mov",".mkv",".avi"}]
        if len(paths)!=1:sys.exit("Need one 240 fps capture for "+stem+" in "+str(root))
        rows.append((stem,*label(decode(paths[0]))))
        print(stem,rows[-1][1])
    with (root/"optical.csv").open("x",newline="") as f:
        w=csv.writer(f);w.writerow(["id","label","film_67_db","film_89_db","reference_67_db","reference_89_db"])
        w.writerows(rows)
if __name__=="__main__":
    if len(sys.argv)!=2:sys.exit("Usage: python check_tones.py video_folder")
    run(Path(sys.argv[1]))

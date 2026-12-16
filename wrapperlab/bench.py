"""Three-slot bench. A trial is a pair of controlled playbacks with interchanged films."""
from pathlib import Path
import subprocess
import numpy as np
from .settings import RATE, PREFIX, LENGTH, PROBES, COMMANDS

X = np.arange(8)-3.5
CENTRES = (16,48,80)
EPS = 1e-9


def decode(path):
    """Read only the intensity stripes. No embedded audio or filename enters inference."""
    path = Path(path).resolve(strict=True)
    if path.suffix.lower() not in (".mkv",".mp4",".mov",".avi"):
        raise ValueError("Use a local MKV, MP4, MOV or AVI fixture clip.")
    cmd = ["ffmpeg","-nostdin","-v","error","-protocol_whitelist","file",
           "-i",str(path),"-map","0:v:0","-an","-sn","-dn","-vf",
           "scale=96:32:flags=area,format=gray","-fps_mode","passthrough",
           "-frames:v",str(LENGTH+1),"-f","rawvideo","-pix_fmt","gray","-"]
    buf = subprocess.check_output(cmd,timeout=120)
    if len(buf) != LENGTH*96*32:
        raise ValueError(f"Expected {LENGTH} distinct frames per take. Verify capture timing.")
    a = np.frombuffer(buf,np.uint8).reshape(LENGTH,32,96)
    return np.stack([a[:,12:20,x-4:x+4].mean(axis=1) for x in CENTRES],axis=1)


def read_edge(strips):
    """Linearized change of grey area under three black-to-white vertical edges."""
    a = np.asarray(strips,dtype=float)
    if a.shape != (LENGTH,3,8) or not np.isfinite(a).all() or a.min()<0 or a.max()>255:
        raise ValueError("Invalid edge data")
    contrast = (a[:,:,-1]-a[:,:,0]).mean(axis=0)
    if contrast.min()<45:
        raise ValueError("Need a dark-to-light edge on each insert. Check orientation.")
    signal = -a.sum(axis=2)/contrast
    return signal-signal.mean(axis=0)


def unit(x):
    return x/(np.linalg.norm(x,axis=-1,keepdims=True)+EPS)


def analyse(take):
    raw = read_edge(take)
    # Outer panels share camera disturbances with the fixed central panel.
    diff = raw[:,[0,2]]-raw[:,1:2]
    p = np.fft.rfft(diff[:PREFIX],axis=0)
    tones = (PROBES*PREFIX//RATE).astype(int)
    gain = 2*abs(p[tones].T)/PREFIX
    ref = raw[PREFIX:,1]
    rms = np.sqrt(np.mean(diff[PREFIX:]**2))
    common = np.std(ref)/(rms+EPS)
    return diff[PREFIX:], gain, float(common), float(rms)


def fingerprint(ga,gb):
    """Cosine similarity under material matching minus similarity under slot matching."""
    an,bn = unit(ga),unit(gb)
    follows_film = float(np.mean(np.sum(an*bn[::-1],axis=1)))
    follows_slot = float(np.mean(np.sum(an*bn,axis=1)))
    return follows_film, follows_slot, follows_film-follows_slot


def features(sig,gain,adaptive):
    # 49 windows of length 160, covering a centred one-second command.
    windows = np.lib.stride_tricks.sliding_window_view(sig,160,axis=0)[::80]
    stft = abs(np.fft.rfft(windows*np.hanning(160),axis=2))[:,:,2:74]
    bands = np.sqrt((stft.reshape(len(stft),2,18,4)**2).mean(axis=-1))
    if adaptive:
        # Normalize per-band using measured pilot response. Clamp to avoid huge gains.
        centres = (np.arange(18)*4+3.5)*RATE/160
        g = np.array([np.interp(centres,PROBES,t) for t in gain])
        g = np.maximum(g,0.18*g.max()+EPS)
        weights = g*g/(g*g+(0.25*g.max())**2+EPS)
        out = (bands*weights/g).sum(axis=1)/(weights.sum(axis=0)+EPS)
    else:
        out = bands.mean(axis=1)
    # Suppress stationary floor and resample the active interval to 12 time bins.
    a = np.maximum(out-np.quantile(out,0.1,axis=0),0)
    level = np.linalg.norm(a,axis=1)
    active = np.flatnonzero(level>0.12*level.max())
    if len(active)<2:
        return np.zeros(216)
    points = np.linspace(active[0],active[-1],12)
    grid = np.stack([np.interp(points,np.arange(len(v)),v) for v in a.T],axis=1)
    # Remove the overall brightness offset in log space. Raw positive features
    # had nearly collinear centroids even across unrelated commands.
    vec = np.log1p(30*grid.ravel()/(grid.max()+EPS))
    return unit(vec-vec.mean())


def measure(ab,ba):
    a,b = analyse(ab),analyse(ba)
    film,slot,delta = fingerprint(a[1],b[1])
    metrics = dict(film=film,slot=slot,delta=delta,
                   common=max(a[2],b[2]),level=min(a[3],b[3]),
                   pilot=float(min(z[1].max(axis=1).min() for z in (a,b))))
    # The same scheduled playback must recur after the swap. Compare like films.
    # Zero lag is deliberate. Mistimed triggers are an invalid bench run.
    metrics["repeat"] = float(np.mean(np.sum(unit(a[0].T)*unit(b[0].T[::-1]),axis=1)))
    reason = "pass"
    for test,why in [(metrics["pilot"]<0.02,"weak pilot"),
                     (metrics["level"]<0.018,"quiet"),
                     (metrics["common"]>0.60,"reference moved"),
                     (film<0.93 or delta<0.08,"swap unverified"),
                     (metrics["repeat"]<0.50,"playback mismatch")]:
        if test:
            reason = why
            break
    views = np.stack([features(z[0],z[1],True) for z in (a,b)])
    plain = unit(sum(features(z[0],z[1],False) for z in (a,b)))
    return dict(metrics=metrics,gate=reason,views=views,plain=plain,adaptive=unit(views.sum(axis=0)))


def train(examples,key="adaptive"):
    """One cosine centroid per command. The list contains (label, measured trial) pairs."""
    if not examples or any(w not in COMMANDS or t["gate"]!="pass" for w,t in examples):
        raise ValueError("Enrolment needs valid, known, physically gated pairs")
    result = []
    for word in COMMANDS:
        rows = [t[key] for w,t in examples if w==word]
        if not rows:
            raise ValueError("Missing enrolment for "+word)
        result.append(unit(np.mean(rows,axis=0)))
    return np.stack(result)


def decide(trial,bank,min_score=0.44,min_gap=0.035):
    if bank.shape != (len(COMMANDS),216) or not np.isfinite(bank).all():
        raise ValueError("Unexpected model")
    scores = bank@trial["adaptive"]
    idx = np.argsort(-scores)
    top = int(idx[0])
    gap = float(scores[top]-scores[idx[1]])
    reason = trial["gate"]
    if reason=="pass":
        if np.any((trial['views']@bank.T).argmax(axis=1)!=top):
            reason = "takes disagree"
        elif scores[top]<min_score:
            reason = "weak match"
        elif gap<min_gap:
            reason = "small margin"
    return dict(decision=COMMANDS[top] if reason=="pass" else "unsure",
                reason=reason,score=float(scores[top]),margin=gap,**trial["metrics"])

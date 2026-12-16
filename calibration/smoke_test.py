"""Check decoding, ignored audio and rigid-reference veto with artificial brightness changes only."""
from pathlib import Path
import tempfile
import numpy as np
import subprocess
from check_tones import label,decode
def main():
    with tempfile.TemporaryDirectory() as d:
        for film,ref,want in [(67,0,"67"),(89,0,"89"),(0,0,"blank"),(67,67,"unsure"),(0,89,"unsure")]:
            path=Path(d)/"screen.mkv"
            rng=np.random.default_rng(337)
            a=rng.normal(127,2,(480,72,128))
            for x,hz in [(32,film),(96,ref)]:
                a[:,28:44,x-8:x+8]+=9*np.sin(2*np.pi*hz*np.arange(480)/240)[:,None,None]
            # Include a deliberately conflicting audio track, even in the blank scene.
            subprocess.run(["ffmpeg","-y","-v","error","-f","rawvideo","-pix_fmt","gray","-s","128x72",
                "-r","240","-i","-","-f","lavfi","-i","sine=frequency=89:duration=2",
                "-c:v","ffv1","-c:a","pcm_s16le",str(path)],input=a.astype("uint8").tobytes(),check=True)
            result=label(decode(path))[0]
            assert want==result,(want,result)
            print("Artificial panel:",film,"reference:",ref,"=>",result)
if __name__=="__main__":main()

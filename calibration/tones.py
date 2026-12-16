"""Make a fresh calibration deck of 18 two-second WAV clips. No recording functions."""
from pathlib import Path
import random, csv, wave, sys, math, array
def generate(root):
    root.mkdir(exist_ok=False,parents=True)
    order=[67,89,0]*6
    random.SystemRandom().shuffle(order)
    with (root/"answer_key.csv").open("w",newline="") as key, (root/"predictions.csv").open("w",newline="") as blank:
        a,b=csv.writer(key),csv.writer(blank)
        a.writerow(["id","label"]);b.writerow(["id","label"])
        for j,frequency in enumerate(order,1):
            trial="trial_%02d"%j
            a.writerow([trial,str(frequency) if frequency else "blank"])
            b.writerow([trial,""])
            t=16000
            clips=array.array('h',(round(3500*math.sin(2*math.pi*frequency*i/t)*
                min(1,i/800,(2*t-1-i)/800)) for i in range(2*t)))
            if sys.byteorder=="big":clips.byteswap()
            with wave.open(str(root/(trial+".wav")),"wb") as w:
                w.setnchannels(1);w.setsampwidth(2);w.setframerate(t);w.writeframes(clips.tobytes())
    print("Created 18 clips and a separate answer key in",root)
if __name__=="__main__":
    if len(sys.argv)!=2: sys.exit("Usage: python tones.py new_folder")
    generate(Path(sys.argv[1]))

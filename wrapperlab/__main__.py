"""Offline command line for the paired-film protocol."""
import argparse
import csv
import json
from pathlib import Path
import subprocess
import wave
import numpy as np
from .settings import COMMANDS, OTHER, VOICES, RATE, LENGTH
from .bench import measure, train, decide, decode
from .phantom import corpus, render, waveform, save_video
from .study import evaluate, save


def demo_model(held):
    data = corpus()
    return train([(word,measure(*render(data[i,j],1000+100*i+j)))
                  for i in range(len(VOICES)) if i!=held
                  for j,word in enumerate(COMMANDS)])


def load_pair(ab,ba):
    if ab.resolve()==ba.resolve():
        raise ValueError("Supply two separate takes with the film inserts swapped")
    return measure(decode(ab),decode(ba))


def enrol(manifest):
    examples=[]
    seen=set()
    with manifest.open(newline='',encoding='utf-8-sig') as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=['word','ab','ba']:
            raise ValueError("CSV header must be word,ab,ba")
        for n,row in enumerate(reader,2):
            if row['word'] not in COMMANDS or not row['ab'] or not row['ba']:
                raise ValueError(f"Invalid manifest row {n}")
            pair=[(manifest.parent/row[k]).resolve() for k in ['ab','ba']]
            if seen.intersection(pair):
                raise ValueError(f"Reused video in row {n}")
            seen.update(pair)
            trial=load_pair(*pair)
            if trial['gate']!='pass':
                raise ValueError(f"Row {n} failed: "+trial['gate'])
            examples.append((row['word'],trial))
    return train(examples)


def print_result(result):
    print(json.dumps(result,indent=2,allow_nan=False))
    print("Screen |",result["decision"].upper()," | ",result["reason"])


def stimuli(voice,directory):
    data=corpus()[VOICES.index(voice)]
    directory.mkdir(parents=True,exist_ok=False)
    for j,label in enumerate(COMMANDS+OTHER+['silence']):
        signal=waveform(data[j] if j<len(data) else np.zeros(RATE))
        # Sample-rate conversion for common playback devices, same scale for all commands.
        a=np.interp(np.arange(4*LENGTH)/4,np.arange(LENGTH),signal)
        with wave.open(str(directory/(label+'.wav')),'wb') as f:
            f.setnchannels(1)
            f.setsampwidth(2)
            f.setframerate(4*RATE)
            f.writeframes(np.clip(np.rint(6000*a),-32767,32767).astype('<i2').tobytes())
    print("Created 15 mono playback files, each including the pilot, in",directory)


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='cmd',required=True)
    for name in ['demo','render']:
        q=sub.add_parser(name,help='Simulate a pair'+(' and save two silent videos' if name=='render' else ' and show a prediction'))
        q.add_argument('--voice',choices=VOICES,default='rms')
        q.add_argument('--word',choices=COMMANDS+OTHER,default='yes')
        q.add_argument('--mode',choices=['normal','blank','common','rigid','weak','locked','shift'],default='normal')
        if name=='render':
            q.add_argument('directory',type=Path)
    q=sub.add_parser('benchmark',help='Reproduce all paired synthetic trials')
    q.add_argument('directory',type=Path,nargs='?',default=Path('results'))
    q=sub.add_parser('stimuli',help='Generate controlled playback WAVs for the bench')
    q.add_argument('directory',type=Path)
    q.add_argument('--voice',choices=VOICES,default='rms')
    q=sub.add_parser('enroll',help='Build a local model from a labelled CSV of trial pairs')
    q.add_argument('manifest',type=Path)
    q.add_argument('output',type=Path)
    q=sub.add_parser('predict',help='Decode one synchronized, two-take bench trial')
    q.add_argument('ab',type=Path)
    q.add_argument('ba',type=Path)
    src=q.add_mutually_exclusive_group(required=True)
    src.add_argument('--model',type=Path)
    src.add_argument('--synthetic-holdout',choices=VOICES,help='Only for testing generated videos')
    a=p.parse_args()
    if a.cmd=='benchmark':
        print(json.dumps(save(evaluate(),a.directory),indent=2))
    elif a.cmd=='stimuli':
        stimuli(a.voice,a.directory)
    elif a.cmd in ['demo','render']:
        i,j=VOICES.index(a.voice),(COMMANDS+OTHER).index(a.word)
        pair=list(render(corpus()[i,j],1000+100*i+j,a.mode))
        if a.cmd=='render':
            a.directory.mkdir(exist_ok=False,parents=True)
            for suffix,view in zip(['ab','ba'],pair):
                save_video(view,a.directory/(suffix+'.mkv'))
            print("Synthetic silent pair written to",a.directory)
        else:
            print("Synthetic trial | voice held out:",a.voice,"| mode:",a.mode)
            print_result(decide(measure(*pair),demo_model(i)))
    elif a.cmd=='enroll':
        bank=enrol(a.manifest)
        a.output.parent.mkdir(exist_ok=True,parents=True)
        with a.output.open('xb') as f:
            np.savez(f,version=1,words=COMMANDS,bank=bank)
        print("Saved local model to",a.output)
    else:
        if a.model:
            with np.load(a.model,allow_pickle=False) as model:
                if int(model['version'])!=1 or list(model['words'])!=COMMANDS:
                    raise ValueError("Model protocol mismatch")
                bank=model['bank']
        else:
            print("Synthetic model for fixture validation only")
            bank=demo_model(VOICES.index(a.synthetic_holdout))
        print_result(decide(load_pair(a.ab,a.ba),bank))


if __name__=='__main__':
    try:
        main()
    except (OSError,ValueError,KeyError,subprocess.SubprocessError) as exc:
        raise SystemExit("Bench error: "+str(exc)) from exc

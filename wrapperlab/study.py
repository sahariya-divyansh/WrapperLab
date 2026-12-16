"""Deterministic leave-one-synthetic-voice-out benchmark and counterexamples."""
import csv
import json
from pathlib import Path
import numpy as np
from .settings import COMMANDS, OTHER, VOICES
from .phantom import render, corpus
from .bench import measure, train, decide


def evaluate():
    waves=corpus()
    labels=COMMANDS+OTHER
    trials={}
    rows=[]
    for v in range(len(VOICES)):
        for w in range(len(COMMANDS)):
            trials[v,w]=measure(*render(waves[v,w],1000+100*v+w))
    for v,voice in enumerate(VOICES):
        examples=[(COMMANDS[j],t) for (i,j),t in trials.items() if i!=v]
        bank=train(examples)
        baseline=train(examples,'plain')
        familiar=[(COMMANDS[j],t) for (i,j),t in trials.items() if i==v]
        replay_bank=train(familiar)
        replay_simple=train(familiar,'plain')
        for condition in ['normal','replay','mismatch','shift','weak','locked','common','blank','rigid','unknown']:
            for w in (range(10,14) if condition=='unknown' else range(10)):
                mode='normal' if condition=='unknown' else condition
                seed=1000+v*100+w
                current,control=bank,baseline
                if condition=="normal":
                    item=trials[v,w]
                elif condition=="replay":
                    seed+=5000
                    item=measure(*render(waves[v,w],seed))
                    current,control=replay_bank,replay_simple
                elif condition=="mismatch":
                    first,_=render(waves[v,w],seed)
                    _,last=render(waves[v,(w+1)%10],seed+10000)
                    item=measure(first,last)
                else:
                    item=measure(*render(waves[v,w],seed,mode))
                result=decide(item,current)
                forced=COMMANDS[int(np.argmax(current@item["adaptive"]))]
                simple=COMMANDS[int(np.argmax(control@item["plain"]))]
                text=labels[w] if condition not in ('blank','rigid','mismatch') else 'none'
                rows.append(dict(condition=condition,voice=voice,truth=text,seed=seed,
                                 plain=simple,adaptive=forced,**result))
    return rows


def summarize(rows):
    groups={}
    for name in dict.fromkeys(r['condition'] for r in rows):
        batch=[r for r in rows if r["condition"]==name]
        valid=name in ('normal','shift','weak','replay')
        shown=[r for r in batch if r['decision']!='unsure']
        groups[name]=dict(n=len(batch),shown=len(shown),correct=sum(r["truth"]==r["decision"] for r in shown) if valid else None,
            plain=sum(r["truth"]==r["plain"] for r in batch) if valid else None,
            adaptive=sum(r["truth"]==r["adaptive"] for r in batch) if valid else None)
    return groups


def save(rows,folder):
    p=Path(folder)
    p.mkdir(exist_ok=True,parents=True)
    summary=summarize(rows)
    with (p/"trials.csv").open('w',encoding='utf8',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    (p/"summary.json").write_text(json.dumps(summary,indent=2)+"\n",encoding="utf8")
    return summary

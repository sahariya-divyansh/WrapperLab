"""Pack the recorded synthetic run into a self-contained offline result viewer."""
import csv
import json
from pathlib import Path

root=Path(__file__).resolve().parents[1]
keys='condition voice truth decision reason score margin film slot delta common level pilot repeat seed'.split()
with (root/'examples'/'trials.csv').open() as file:
    rows=[[r[k] if j<5 else round(float(r[k]),6) for j,k in enumerate(keys)] for r in csv.DictReader(file)]
template=(root/'tools'/'dashboard.template.html').read_text(encoding='utf8')
payload=json.dumps(rows,separators=(',',':')).replace('<',r'\u003c')
(root/'docs'/'WrapperLab.html').write_text(template.replace('/*RESULTS*/[]',payload),encoding='utf8')

"""Regenerate the Chernobyl Part 1 voices with kokoro-onnx (exact settings used for the reference build).
usage: python3 gen_voices.py  (needs kokoro-v1.0.onnx + voices-v1.0.bin next to this file, and pch1lines.json for the texts/start times)"""
import json, numpy as np, soundfile as sf, os
from kokoro_onnx import Kokoro
k = Kokoro('kokoro-v1.0.onnx', 'voices-v1.0.bin')
L = json.load(open('pch1lines.json'))
V = {'KATYA': ('af_sky', 1.18), 'MAMA': ('af_heart', 1.15), 'PETROV': ('am_onyx', 1.12), 'MISHA': ('am_puck', 1.22)}
LIMIT = {'l1': 5.0, 'l2': 2.2, 'l3': 2.9, 'l4': 3.2, 'l5': 5.0, 'l6': 4.4, 'l7': 5.5, 'l8': 5.0, 'l9': 3.85, 'l10': 3.0}   # max length before the next line starts
os.makedirs('vo', exist_ok=True)
for l in L:
    vo, sp = V[l['who']]
    for _ in range(4):
        a, sr = k.create(l['text'], voice=vo, speed=sp, lang='en-us')
        nz = np.where(np.abs(a) > 0.01)[0]; a = a[max(0, nz[0] - 500): nz[-1] + 1500]
        if len(a) / sr <= LIMIT[l['key']]: break
        sp += 0.06
    sf.write('vo/%s.wav' % l['key'], a, sr); print(l['key'], l['who'], vo, round(sp, 2), round(len(a) / sr, 2))

"""Що модель MobileNetV2 бачить на кадрах вашого відео (вибір CLASS_IDS).
Запуск з кореня репозиторію: python ai/explore.py
"""
from collections import Counter, defaultdict

import numpy as np

from detect import Detector, labels, probabilities, sample

names = labels()
det = Detector()
top1, top5, best = Counter(), Counter(), defaultdict(float)
frames = sample(30, shift=0.5)
for i, frame in enumerate(frames):
    p = probabilities(det.infer(det.pre(frame)))
    order = np.argsort(p)[::-1][:5]
    print(f"кадр {i:02d} (сума класів-виробів {det.score(det.infer(det.pre(frame))):.2f}):",
          ", ".join(f"{names[c]}={p[c]:.2f}" for c in order))
    top1[int(order[0])] += 1
    for c in order:
        top5[int(c)] += 1
        best[int(c)] = max(best[int(c)], float(p[c]))
print(f"\nКлас (id): кадрів у top-1 / у top-5 з {len(frames)}, найбільша імовірність")
for c, n in top5.most_common(12):
    print(f"  {c:4d} {names[c]:24s} {top1[c]:2d} / {n:2d}   {best[c]:.2f}")

"""Зберігає кадри з підписами top-3 класів у data/explore/ (діагностика).
Запуск з кореня репозиторію: python ai/show.py
"""
import os

import cv2
import numpy as np

from detect import Detector, labels, probabilities, sample

names = labels()
det = Detector()
os.makedirs("data/explore", exist_ok=True)
for i, frame in enumerate(sample(30, shift=0.5)):
    p = probabilities(det.infer(det.pre(frame)))
    for k, c in enumerate(np.argsort(p)[::-1][:3]):
        cv2.putText(frame, f"{names[c]} {p[c]:.2f}", (20, 50 + 45 * k),
                    cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 255, 0), 3,
                    cv2.LINE_AA)
    cv2.imwrite(f"data/explore/{i:02d}.jpg", frame)
print("Кадри з підписами: data/explore/")

"""Виріб у зоні контролю: класифікація кадру моделлю MobileNetV2 в ONNX Runtime.
Предметна область 9: контроль якості на виробничій лінії.
Функція: «є виріб (мішок) у зоні контролю — так/ні».
Запуск з кореня репозиторію: python ai/detect.py (перевірка моделі)
"""
import cv2
import numpy as np
import onnxruntime as ort

SRC = "data/source.mp4"
MODELS = {"float32": "ai/models/mobilenetv2-12.onnx",
          "int8": "ai/models/mobilenetv2-12_int8.onnx"}
LABELS_FILE = "ai/models/imagenet_classes.txt"
SIZE = 224  # сторона входу моделі, пікселів
# Класи ImageNet: у моделі немає класу «мішок». Замінники — видовжені
# циліндричні предмети: 471 cannon, 472 canoe, 833 submarine. Обрано за
# ai/explore.py на кадрах зі зсувом 0,5 (не на кадрах оцінки точності).
CLASS_IDS = (471, 472, 833)
THRESHOLD = 0.3  # зафіксовано наперед, не підбирався за розміткою
# Зона контролю (x0, y0, x1, y1) — частки кадру джерела; та сама, що в ЛР 2
ROI = (0.15, 0.15, 0.85, 0.85)
MEAN = np.array([0.485, 0.456, 0.406], np.float32)  # нормалізація ImageNet
STD = np.array([0.229, 0.224, 0.225], np.float32)


def labels():
    with open(LABELS_FILE, encoding="utf-8") as f:
        return [line.strip() for line in f]


def crop(frame):
    """Обрізання кадру джерела до зони контролю (без збільшення)."""
    h, w = frame.shape[:2]
    x0, y0, x1, y1 = ROI
    return frame[int(h * y0):int(h * y1), int(w * x0):int(w * x1)].copy()


def probabilities(out):
    """Імовірності 1000 класів (softmax, якщо модель віддала оцінки)."""
    v = out[0][0].astype(np.float64)
    if v.min() >= 0 and abs(v.sum() - 1) < 1e-2:  # уже імовірності
        return v
    e = np.exp(v - v.max())
    return e / e.sum()


class Detector:
    """Три етапи кадру аналізу: pre (t_пд), infer (t_м), post (t_пс)."""

    def __init__(self, variant="float32", threads=0):
        so = ort.SessionOptions()
        so.intra_op_num_threads = threads  # 0 — усі фізичні ядра
        self.sess = ort.InferenceSession(
            MODELS[variant], so, providers=["CPUExecutionProvider"])
        self.name = self.sess.get_inputs()[0].name

    def pre(self, frame):
        """Кадр BGR → тензор float32 1 × 3 × 224 × 224, RGB, нормалізовано."""
        small = cv2.resize(frame, (SIZE, SIZE), interpolation=cv2.INTER_AREA)
        rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB).astype(np.float32) / 255
        x = ((rgb - MEAN) / STD).transpose(2, 0, 1)[np.newaxis]
        return np.ascontiguousarray(x, dtype=np.float32)

    def infer(self, x):
        """Виведення: 1000 оцінок класів ImageNet."""
        return self.sess.run(None, {self.name: x})

    def score(self, out):
        """Сумарна імовірність класів, що вважаються виробом."""
        return float(probabilities(out)[list(CLASS_IDS)].sum())

    def post(self, out):
        """Виріб є → [рамка на весь кадр], немає → []; підрахунок 1 або 0."""
        return [[0.0, 0.0, 1.0, 1.0]] if self.score(out) >= THRESHOLD else []

    def __call__(self, frame):
        return self.post(self.infer(self.pre(frame)))


def sample(count, shift=0.0):
    """count кадрів зони контролю, рівномірно розподілених по відео;
    shift — зсув, 0…1. Кадри обрізано так само, як у конвеєрі."""
    cap = cv2.VideoCapture(SRC)
    total = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    frames = []
    for i in range(count):
        cap.set(cv2.CAP_PROP_POS_FRAMES, int((i + shift) * total / count))
        ok, frame = cap.read()
        if ok:
            frames.append(crop(frame))
    cap.release()
    return frames


if __name__ == "__main__":
    det = Detector()
    for t in det.sess.get_inputs() + det.sess.get_outputs():
        print(t.name, t.shape, t.type)
    print("Виріб у кадрах (1 — є):", [len(det(f)) for f in sample(10)])

# Модель: MobileNetV2 (ONNX)

| Поле | Значення |
|---|---|
| Модель | MobileNetV2, `mobilenetv2-12.onnx` |
| Джерело | https://github.com/onnx/models/raw/main/validated/vision/classification/mobilenet/model/mobilenetv2-12.onnx |
| Ліцензія | Apache 2.0 |
| SHA-256 | `c0c3f76d93fa3fd6580652a45618618a220fced18babf65774ed169de0432ad5` (звірено) |
| Набір операторів | opset 12 |
| Розмір файлу | 13,96 МБ (float32), 3,60 МБ (int8) |
| Вхід | `input`: float32, N × 3 × 224 × 224, RGB, нормалізація ImageNet (середнє 0,485/0,456/0,406; σ 0,229/0,224/0,225) |
| Вихід | `output`: 1000 оцінок класів ImageNet |
| Набір даних | ImageNet-1k (назви класів — `ai/models/imagenet_classes.txt`) |
| Класи, що вважаються виробом | 471 `cannon`, 472 `canoe`, 833 `submarine` — замінники, бо в ImageNet немає класу «мішок» |
| Поріг | 0,3 (сума імовірностей цих класів); зафіксовано наперед |

Чому не SSD-MobileNet: на кадрах відео (мішки на стрічці) у COCO немає відповідного
класу, а модель давала рамки на весь кадр з класами `airplane` і `person`.

Файли `.onnx` у Git не додаються (`ai/models/*.onnx` у `.gitignore`). Квантована
модель `mobilenetv2-12_int8.onnx` створюється командою `python ai/quantize.py`.

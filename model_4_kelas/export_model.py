import torch
import torchvision
import onnx
from pathlib import Path

# 1. Siapkan model EfficientNet-B0 dengan 4 kelas
model = torchvision.models.efficientnet_b0(weights=None)
model.classifier[1] = torch.nn.Linear(1280, 4)

# 2. Muat checkpoint
checkpoint = torch.load(
    "best_model_first.pth",
    map_location="cpu",
    weights_only=True
)

model.load_state_dict(checkpoint)
model.eval()

print("Checkpoint berhasil dimuat.")

# 3. Buat input dummy berukuran 224 x 224
dummy_input = torch.randn(1, 3, 224, 224)

# 4. Export menjadi ONNX
output_path = "waste_model_rebuilt.onnx"

torch.onnx.export(
    model,
    dummy_input,
    output_path,
    input_names=["input"],
    output_names=["output"],
    opset_version=17,
    dynamo=False,
    external_data=False
)

print("Export ONNX selesai.")

# 5. Periksa file ONNX
onnx_model = onnx.load(output_path)
onnx.checker.check_model(onnx_model)

print("ONNX valid!")
print("Ukuran file:", Path(output_path).stat().st_size, "bytes")
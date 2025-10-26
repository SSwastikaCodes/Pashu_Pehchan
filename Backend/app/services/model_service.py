from __future__ import annotations
import os
import io
import logging
from typing import Dict, Any, Tuple
from PIL import Image
import numpy as np
from flask import current_app

_logger = logging.getLogger(__name__)

_model = None
_model_type = None
_model_meta = {}


def _find_model_path(base_dir: str) -> Tuple[str | None, str | None]:
    # Check common model files
    candidates = []
    for root, _, files in os.walk(base_dir):
        for f in files:
            lower = f.lower()
            if lower.endswith((".keras", ".h5")):
                candidates.append(("tensorflow", os.path.join(root, f)))
            elif lower.endswith((".pt", ".pth")):
                candidates.append(("torch", os.path.join(root, f)))
            elif lower.endswith(".onnx"):
                candidates.append(("onnx", os.path.join(root, f)))
    # Prefer final model
    for t, p in candidates:
        if "final" in os.path.basename(p).lower():
            return t, p
    return candidates[0] if candidates else (None, None)


def load_model_on_startup(app):
    global _model, _model_type, _model_meta
    base_dir = app.config.get("MODEL_BASE_DIR")
    mtype, mpath = _find_model_path(base_dir)
    if not mpath:
        nb_path = os.path.join(base_dir, "training2.ipynb")
        if os.path.exists(nb_path):
            _logger.warning(
                "No serialized model found. Convert notebook to script with: \n"
                "jupyter nbconvert --to script training2.ipynb --output model_export.py"
            )
        else:
            _logger.warning("No model found under %s", base_dir)
        return

    _model_type = mtype
    _model_meta = {"path": mpath, "type": mtype}

    try:
        if mtype == "tensorflow":
            import tensorflow as tf  # type: ignore
            _model = tf.keras.models.load_model(mpath)
        elif mtype == "torch":
            import torch  # type: ignore
            _model = torch.jit.load(mpath) if mpath.endswith(".pt") else torch.load(mpath, map_location="cpu")
            _model.eval()
        elif mtype == "onnx":
            import onnxruntime as ort  # type: ignore
            _model = ort.InferenceSession(mpath)
        else:
            _logger.warning("Unsupported model type")
            return
        _logger.info("Loaded model %s from %s", mtype, mpath)
    except Exception as e:
        _logger.exception("Failed to load model: %s", e)
        _model = None


def _preprocess(image_bytes: bytes) -> np.ndarray:
    img_size = current_app.config.get("MODEL_IMG_SIZE", (224, 224))
    with Image.open(io.BytesIO(image_bytes)) as img:
        img = img.convert("RGB").resize(img_size)
    arr = np.asarray(img).astype("float32") / 255.0
    arr = np.expand_dims(arr, 0)
    return arr


def predict(image_bytes: bytes) -> Dict[str, Any]:
    if _model is None:
        return {"labels": [], "confidences": [], "model": _model_meta}

    x = _preprocess(image_bytes)
    labels: list[str] = []
    confidences: list[float] = []

    try:
        if _model_type == "tensorflow":
            import tensorflow as tf  # type: ignore
            preds = _model.predict(x)
            confidences = preds[0].tolist()
        elif _model_type == "torch":
            import torch  # type: ignore
            with torch.no_grad():
                tx = torch.from_numpy(x.transpose(0, 3, 1, 2))
                out = _model(tx)
                preds = out.softmax(dim=1).cpu().numpy()
                confidences = preds[0].tolist()
        elif _model_type == "onnx":
            input_name = _model.get_inputs()[0].name
            preds = _model.run(None, {input_name: x.astype(np.float32)})[0]
            confidences = preds[0].tolist()
        else:
            pass

        # Placeholder class names; update with actual labels
        class_names = ["Gir", "Frieswal", "Murrah", "Hallikar"]
        top_indices = np.argsort(confidences)[::-1]
        labels = [class_names[i] if i < len(class_names) else f"class_{i}" for i in top_indices[:3]]
        conf_sorted = [float(confidences[i]) for i in top_indices[:3]]
        return {"labels": labels, "confidences": conf_sorted, "model": _model_meta}
    except Exception as e:
        _logger.exception("Prediction failed: %s", e)
        return {"labels": [], "confidences": [], "model": _model_meta, "error": str(e)}

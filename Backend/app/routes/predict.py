from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from bson import ObjectId
import requests
from ..services.db import get_db, get_fs
from ..services import model_service
from ..models.schemas import PredictRequest

predict_bp = Blueprint("predict", __name__)


@predict_bp.post("/predict")
@jwt_required(optional=True)
def predict():
    user_id = get_jwt_identity()

    image_bytes = None
    file_id = None

    if "file" in request.files:
        f = request.files["file"]
        image_bytes = f.read()
    else:
        # JSON body
        try:
            body = PredictRequest.model_validate_json(request.data)
        except Exception as e:
            return jsonify({"error": "Invalid request", "detail": str(e)}), 400
        if body.fileId:
            try:
                oid = ObjectId(body.fileId)
            except Exception:
                return jsonify({"error": "Invalid fileId"}), 400
            fs = get_fs()
            gridout = fs.get(oid)
            image_bytes = gridout.read()
            file_id = body.fileId
        elif body.url:
            resp = requests.get(body.url, timeout=10)
            if resp.status_code != 200:
                return jsonify({"error": "Failed to download image"}), 400
            image_bytes = resp.content
        else:
            return jsonify({"error": "Provide file, fileId, or url"}), 400

    result = model_service.predict(image_bytes)

    # Save prediction record
    db = get_db()
    record = {
        "userId": user_id,
        "fileId": file_id,
        "output": result,
        "createdAt": datetime.utcnow(),
    }
    db["predictions"].insert_one(record)

    return jsonify(result), 200

from flask import Blueprint, request, jsonify, current_app, Response
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from bson import ObjectId
from ..services.db import get_db, get_fs

uploads_bp = Blueprint("uploads", __name__)


@uploads_bp.post("/upload")
@jwt_required()
def upload_file():
    if "file" not in request.files:
        return jsonify({"error": "File is required"}), 400
    file = request.files["file"]
    if file.filename == "":
        return jsonify({"error": "Empty filename"}), 400

    fs = get_fs()
    db = get_db()
    user_id = get_jwt_identity()

    file_id = fs.put(file.stream, filename=file.filename, contentType=file.mimetype)
    meta = {
        "ownerId": user_id,
        "fileId": str(file_id),
        "filename": file.filename,
        "contentType": file.mimetype,
        "size": file.content_length or 0,
        "uploadedAt": datetime.utcnow(),
    }
    db["uploads"].insert_one(meta)
    return jsonify({"fileId": str(file_id)}), 201


@uploads_bp.get("/uploads/<file_id>")
def get_file(file_id: str):
    try:
        oid = ObjectId(file_id)
    except Exception:
        return jsonify({"error": "Invalid file id"}), 400

    fs = get_fs()
    try:
        gridout = fs.get(oid)
    except Exception:
        return jsonify({"error": "File not found"}), 404

    headers = {
        "Content-Type": gridout.content_type or "application/octet-stream",
        "Cache-Control": "public, max-age=86400",
    }
    return Response(gridout.read(), headers=headers)

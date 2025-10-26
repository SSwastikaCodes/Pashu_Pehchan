from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from ..services.db import get_db

history_bp = Blueprint("history", __name__)


@history_bp.get("/history")
@jwt_required()
def get_history():
    user_id = get_jwt_identity()
    db = get_db()

    page = int(request.args.get("page", 1))
    page_size = int(request.args.get("pageSize", 20))
    label = request.args.get("label")
    min_conf = request.args.get("minConfidence")
    start_date = request.args.get("startDate")
    end_date = request.args.get("endDate")

    query = {"userId": user_id}

    if start_date or end_date:
        dt_query = {}
        if start_date:
            dt_query["$gte"] = datetime.fromisoformat(start_date)
        if end_date:
            dt_query["$lte"] = datetime.fromisoformat(end_date)
        query["createdAt"] = dt_query

    if label:
        query["output.labels"] = label

    if min_conf:
        try:
            query["output.confidences.0"] = {"$gte": float(min_conf)}
        except ValueError:
            return jsonify({"error": "Invalid minConfidence"}), 400

    cur = db["predictions"].find(query).sort("createdAt", -1).skip((page - 1) * page_size).limit(page_size)
    items = []
    for doc in cur:
        doc["_id"] = str(doc["_id"])
        items.append(doc)

    total = db["predictions"].count_documents(query)

    return jsonify({"items": items, "page": page, "pageSize": page_size, "total": total}), 200

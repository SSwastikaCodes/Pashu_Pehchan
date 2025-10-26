from flask import Blueprint, request, jsonify
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from ..services.db import get_db
from ..services.chatbot_service import ChatbotAdapter
from ..models.schemas import ChatRequest

chat_bp = Blueprint("chat", __name__)


@chat_bp.post("/chat")
@jwt_required(optional=True)
def chat_once():
    try:
        data = ChatRequest.model_validate_json(request.data)
    except Exception as e:
        return jsonify({"error": "Invalid request", "detail": str(e)}), 400

    user_id = get_jwt_identity()
    adapter = ChatbotAdapter()
    reply = adapter.ask(data.message)

    db = get_db()
    rec = {
        "userId": user_id,
        "message": data.message,
        "botReply": reply,
        "createdAt": datetime.utcnow(),
    }
    ins = db["chats"].insert_one(rec)

    return jsonify({"reply": reply, "messageId": str(ins.inserted_id)}), 200


@chat_bp.get("/chat/history")
@jwt_required()
def chat_history():
    user_id = get_jwt_identity()
    db = get_db()
    cur = db["chats"].find({"userId": user_id}).sort("createdAt", -1).limit(100)
    items = []
    for d in cur:
        d["_id"] = str(d["_id"])
        items.append(d)
    return jsonify({"items": items}), 200

from __future__ import annotations
import os
import requests
from typing import Tuple
from flask import current_app


class ChatbotAdapter:
    def __init__(self):
        self.mode = current_app.config.get("CHATBOT_MODE", "local")
        self.server_url = current_app.config.get("CHATBOT_SERVER_URL")
        self._local_loaded = False

    def _ensure_local(self):
        if self._local_loaded:
            return
        # Try to import Chatbot logic
        try:
            from sentence_transformers import SentenceTransformer
            from sklearn.metrics.pairwise import cosine_similarity
            import numpy as np
            import json
            import os as _os

            base = _os.path.abspath(_os.path.join(_os.path.dirname(__file__), "../../../Chatbot"))
            kb_path = _os.path.join(base, "knowledge_base_multilingual.json")
            emb_path = _os.path.join(base, "kb_embeddings.npy")

            self.embed_model = SentenceTransformer('sentence-transformers/distiluse-base-multilingual-cased-v2')
            with open(kb_path, 'r', encoding='utf-8') as f:
                self.kb = json.load(f)
            kb_questions = []
            for entry in self.kb:
                kb_questions.append(entry['question_en'])
                if entry.get('question_hi'):
                    kb_questions.append(entry['question_hi'])

            if _os.path.exists(emb_path):
                import numpy as _np
                self.kb_embeddings = _np.load(emb_path)
            else:
                self.kb_embeddings = self.embed_model.encode(kb_questions, convert_to_tensor=False, batch_size=64)
                _np.save(emb_path, self.kb_embeddings)

            self._local_loaded = True
        except Exception as e:
            raise RuntimeError(f"Failed to initialize local chatbot: {e}")

    def ask(self, message: str) -> str:
        if self.mode == "proxy" and self.server_url:
            resp = requests.post(self.server_url.rstrip('/') + '/api/chat', json={"message": message}, timeout=15)
            if resp.status_code == 200:
                return resp.json().get("reply", "")
            return ""
        # local
        self._ensure_local()
        # Simplified retrieval similar to Chatbot/app.py
        user_embedding = self.embed_model.encode([message], convert_to_tensor=False)
        from sklearn.metrics.pairwise import cosine_similarity
        import numpy as np
        similarities = cosine_similarity(user_embedding, self.kb_embeddings)[0]
        top_idx = int(np.argmax(similarities))
        top_similarity = float(similarities[top_idx])
        if top_similarity < 0.5:
            return "Sorry, I can only answer questions related to the cattle and buffalo breed prediction model. Please specify the breed before asking for better answers."
        kb_index = top_idx // 2
        # language detection
        if any('\u0900' <= c <= '\u097F' for c in message):
            return self.kb[kb_index].get('answer_hi', self.kb[kb_index]['answer_en'])
        return self.kb[kb_index]['answer_en']

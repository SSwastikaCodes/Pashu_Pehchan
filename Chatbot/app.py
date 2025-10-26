from flask import Flask, request, render_template
from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json
import os

app = Flask(__name__)

# ------------------------------
# Load multilingual model
# ------------------------------
embed_model = SentenceTransformer('sentence-transformers/distiluse-base-multilingual-cased-v2')

# ------------------------------
# Load knowledge base
# ------------------------------
with open('knowledge_base_multilingual.json', 'r', encoding='utf-8') as f:
    kb = json.load(f)

# Combine questions for embedding
kb_questions = []
for entry in kb:
    kb_questions.append(entry['question_en'])
    if entry.get('question_hi'):  # safe check
        kb_questions.append(entry['question_hi'])

# Load or compute embeddings
if os.path.exists('kb_embeddings.npy'):
    kb_embeddings = np.load('kb_embeddings.npy')
    print(f"✅ Loaded KB embeddings from file: {kb_embeddings.shape}")
else:
    kb_embeddings = embed_model.encode(kb_questions, convert_to_tensor=False, batch_size=64)
    np.save('kb_embeddings.npy', kb_embeddings)
    print(f"✅ Computed and saved KB embeddings: {kb_embeddings.shape}")

chat_history = []

# ------------------------------
# Helper functions
# ------------------------------
def detect_language(text):
    """Simple Hindi/English detection based on Unicode"""
    if any('\u0900' <= c <= '\u097F' for c in text):
        return 'hi'
    return 'en'

def retrieve_similar_entry(user_question, threshold=0.5):
    """Return the most similar KB answer"""
    # Encode user question
    user_embedding = embed_model.encode([user_question], convert_to_tensor=False)
    
    # Compute cosine similarity
    similarities = cosine_similarity(user_embedding, kb_embeddings)[0]
    top_idx = np.argmax(similarities)
    top_similarity = similarities[top_idx]

    # If similarity is too low, return default message
    if top_similarity < threshold:
        return "Sorry, I can only answer questions related to the cattle and buffalo breed prediction model. Please specify the breed before asking for better answers." \
            if detect_language(user_question) == 'en' else \
            "माफ़ कीजिए, मैं केवल गाय और भैंस से संबंधित प्रश्नों का उत्तर दे सकता हूँ। कृपया बेहतर उत्तर के लिए नस्ल निर्दिष्ट करें।"

    # Map index back to KB entry
    kb_index = top_idx // 2  # because we stored both EN + HI questions
    lang = detect_language(user_question)

    return kb[kb_index]['answer_en'] if lang == 'en' else kb[kb_index].get('answer_hi', kb[kb_index]['answer_en'])

# ------------------------------
# Flask routes
# ------------------------------
@app.route("/", methods=["GET", "POST"])
def index():
    global chat_history
    answer = None
    if request.method == "POST":
        user_question = request.form['question']
        answer = retrieve_similar_entry(user_question)
        chat_history.append({"question": user_question, "answer": answer})

    return render_template("chat.html", answer=answer, history=chat_history)

# ------------------------------
# Run app
# ------------------------------
if __name__ == "__main__":
    app.run(debug=True)





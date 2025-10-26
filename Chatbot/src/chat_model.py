from sentence_transformers import SentenceTransformer
import json
import numpy as np

# Load the updated multilingual knowledge base
with open('knowledge_base_multilingual.json', 'r', encoding='utf-8') as f:
    kb = json.load(f)

# Load a multilingual embedding model
embed_model = SentenceTransformer('sentence-transformers/distiluse-base-multilingual-cased-v2')

# Combine English and Hindi questions for embeddings
kb_questions = []
for entry in kb:
    kb_questions.append(entry['question_en'])
    kb_questions.append(entry['question_hi'])

# Compute and save multilingual embeddings
kb_embeddings = embed_model.encode(kb_questions, convert_to_tensor=False)
np.save('kb_embeddings.npy', kb_embeddings)

print(f"✅ Saved multilingual embeddings for {len(kb_questions)} questions.")


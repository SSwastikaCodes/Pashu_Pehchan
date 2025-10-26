from googletrans import Translator
import json
import numpy as np

translator = Translator()

with open('knowledge_base.json', 'r', encoding='utf-8') as f:
    kb_en = json.load(f)

kb_multilingual = []

total_entries = len(kb_en)

for idx, entry in enumerate(kb_en, start=1):
    print(f"Translating entry {idx} of {total_entries}...")

    try:
        question_hi = translator.translate(entry['question'], src='en', dest='hi').text
        answer_hi = translator.translate(entry['answer'], src='en', dest='hi').text

        kb_multilingual.append({
            "question_en": entry['question'],
            "answer_en": entry['answer'],
            "question_hi": question_hi,
            "answer_hi": answer_hi
        })

    except Exception as e:
        print(f"Error translating entry {idx}: {e}")
        # Fallback to original text if translation fails
        kb_multilingual.append({
            "question_en": entry['question'],
            "answer_en": entry['answer'],
            "question_hi": entry['question'],
            "answer_hi": entry['answer']
        })

# Save the multilingual knowledge base
output_path = 'knowledge_base_multilingual.json'
with open(output_path, 'w', encoding='utf-8') as f:
    json.dump(kb_multilingual, f, indent=4, ensure_ascii=False)

print(f"\n✅ Multilingual knowledge base saved to {output_path}")


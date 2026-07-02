import json
import re
import spacy

nlp = spacy.load("fr_core_news_sm")


def salaire_num(txt):
    # un seul nombre par chaine ; le k/K veut dire milliers
    m = re.search(r"(\d+)\s*(k)?", txt, re.IGNORECASE)
    val = int(m.group(1))
    if m.group(2):
        val *= 1000
    return val


with open("outputs/raw_jobs.json", encoding="utf-8") as f:
    offres = json.load(f)

cleaned = []
for o in offres:
    doc = nlp(o["description"])
    tokens = [t.text.lower() for t in doc if t.is_alpha and not t.is_stop]
    cleaned.append({
        "id_offre": o["id_offre"],
        "titre": o["titre"],
        "salaire_num": salaire_num(o["salaire_brut"]),
        "tokens_description": tokens,
    })

with open("outputs/cleaned_jobs.json", "w", encoding="utf-8") as f:
    json.dump(cleaned, f, ensure_ascii=False, indent=2)

print(len(cleaned), "offres nettoyees")

import json
import math

with open("outputs/cleaned_jobs.json", encoding="utf-8") as f:
    offres = json.load(f)

N = len(offres)

# frequence documentaire : nb de docs contenant le token
df = {}
for o in offres:
    for t in set(o["tokens_description"]):
        df[t] = df.get(t, 0) + 1

idf = {t: math.log(N / df[t]) for t in df}

# index inverse TF-IDF {token: {id_offre: poids}} + vecteur par offre
index = {}
doc_vec = {}
for o in offres:
    ido = o["id_offre"]
    doc_vec[ido] = {}
    for t in set(o["tokens_description"]):
        tf = o["tokens_description"].count(t)
        w = math.log(1 + tf) * idf[t]
        index.setdefault(t, {})[ido] = w
        doc_vec[ido][t] = w

with open("outputs/tfidf_index.json", "w", encoding="utf-8") as f:
    json.dump(index, f, ensure_ascii=False, indent=2)


def cosinus(vp, vo):
    dot = sum(vp[t] * vo[t] for t in vp if t in vo)
    n1 = math.sqrt(sum(v * v for v in vp.values()))
    n2 = math.sqrt(sum(v * v for v in vo.values()))
    if n1 == 0 or n2 == 0:
        return 0.0
    return dot / (n1 * n2)


profils = {
    "Profil_A": ["python", "sql", "spark", "hadoop", "scala"],
    "Profil_B": ["python", "transformers", "nlp", "pytorch", "regex"],
    "Profil_C": ["python", "django", "api", "git", "bash"],
}

recommendations = {}
for nom, skills in profils.items():
    # le profil est represente par les poids IDF de ses competences
    vp = {t: idf[t] for t in skills if t in idf}
    scores = [(o["id_offre"], cosinus(vp, doc_vec[o["id_offre"]])) for o in offres]
    scores.sort(key=lambda x: (-x[1], x[0]))
    recommendations[nom] = [{"id_offre": i, "score": round(s, 4)} for i, s in scores[:3]]

with open("outputs/recommendations.json", "w", encoding="utf-8") as f:
    json.dump(recommendations, f, ensure_ascii=False, indent=2)

print("index :", len(index), "tokens ; reco :", list(recommendations))

import json
import os
import urllib.request
from bs4 import BeautifulSoup

id_etu = "aramsis"
base = "https://www-inf.telecom-sudparis.eu/COURS/CSC4538/Supports/?page=exercices/project&id=" + id_etu + "&p="


def get_page(p):
    return urllib.request.urlopen(base + str(p)).read().decode("utf-8")


offres = []
p = 1
while True:
    soup = BeautifulSoup(get_page(p), "html.parser")
    boxes = soup.find_all(attrs={"data-ref": True})
    if not boxes:
        break
    for box in boxes:
        titre = box.find("h2").getText().strip()
        description = ""
        salaire = ""
        # les classes CSS changent selon l'id, on repere le salaire par le mot Remuneration
        for div in box.find_all("div"):
            if "Rémunération" in div.getText():
                salaire = div.getText().strip()
            else:
                # on retire le span cache avant de lire la description
                for s in div.find_all("span"):
                    s.decompose()
                description = div.getText().strip()
        offres.append({
            "id_offre": box["data-ref"],
            "titre": titre,
            "description": description,
            "salaire_brut": salaire,
        })
    p += 1

os.makedirs("outputs", exist_ok=True)
with open("outputs/raw_jobs.json", "w", encoding="utf-8") as f:
    json.dump(offres, f, ensure_ascii=False, indent=2)

print(len(offres), "offres extraites")

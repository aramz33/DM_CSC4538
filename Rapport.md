# Rapport - Moteur de recommandation d'offres d'emploi

## Exercice 1 : Collecte des données (Web Scraping)

### Méthodologie de ciblage

Le portail génère des noms de classes CSS différents selon la session, donc je ne cible
jamais par classe. Chaque offre est un `div` qui porte un attribut `data-ref` stable, je les
récupère avec `find_all(attrs={"data-ref": True})`. Dans une offre, le titre est le `h2`. Il
reste deux `div` : celui qui contient le mot "Rémunération" est le salaire, l'autre est la
description. La description cache un `span` invisible (opacity 0.01, 1px) que je retire avec
`decompose()` avant de lire le texte, sinon il pollue la description.

### Gestion de la pagination

Le numéro de page passe par le paramètre `p` de l'URL. Je pars de `p=1` et j'incrémente dans
une boucle `while True`. À chaque page je récupère les offres via `data-ref` : si la page ne
contient plus aucun élément avec `data-ref`, la liste est vide et je fais un `break`. C'est la
condition d'arrêt.

### Volumétrie

Le script extrait 150 offres pour mon identifiant (aramsis).

### Extrait des données

Les deux premières offres de `outputs/raw_jobs.json` :

```json
[
  {
    "id_offre": "aramsis_1",
    "titre": "Développeur Backend",
    "description": "Leader sur notre marché, nous recrutons un expert pour piloter nos nouveaux projets ambitieux. Au quotidien, vous manipulerez django, scala, fastapi, git pour extraire de la valeur de nos corpus textuels massifs. La connaissance de le scraping web fera la différence lors des entretiens.",
    "salaire_brut": "Rémunération : Package : 74200 €/an"
  },
  {
    "id_offre": "aramsis_2",
    "titre": "Data Analyst",
    "description": "Envie d'un nouveau défi ? Venez apporter votre expertise technique au sein de notre DSI. Le poste requiert une maîtrise absolue de mongodb, aws, gcp, api afin de garantir la scalabilité de nos services. Vous serez également amené à monter en compétence sur l'architecture microservices.",
    "salaire_brut": "Rémunération : Rémunération : 60000 EUR"
  }
]
```

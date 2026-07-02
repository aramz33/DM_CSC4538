# Rapport - Moteur de recommandation d'offres d'emploi

## Exercice 1 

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

## Exercice 2

### Expression régulière

Pour le salaire j'utilise une seule regex :

```python
m = re.search(r"(\d+)\s*(k)?", txt, re.IGNORECASE)
val = int(m.group(1))
if m.group(2):
    val *= 1000
```

Le premier groupe `(\d+)` capture le nombre, et il n'y a qu'un seul nombre par chaîne donc
pas d'ambiguïté. Le deuxième groupe `(k)?` est optionnel : si un `k` (ou `K`) suit le nombre,
c'est que le montant est en milliers, donc je multiplie par 1000. Ça couvre les six formats
présents dans mes données : `66k€`, `49 K euros`, `70900 euros`, `74200 €/an`, `60000 EUR`,
`51900€`. Résultat : un entier annuel dans tous les cas (par exemple `66k€` et `66000 euros`
donnent tous les deux 66000).

### Choix des outils NLP

J'ai utilisé spaCy avec le modèle français `fr_core_news_sm`. C'est l'outil vu en cours pour
la normalisation : il fournit un tokeniseur français (il gère les élisions comme `l'`), une
liste de mots vides via `token.is_stop`, et les attributs `token.is_alpha` / `token.is_punct`.
Je garde uniquement les tokens qui sont alphabétiques et qui ne sont pas des mots vides, et je
les passe en minuscules. `is_alpha` écarte déjà la ponctuation et les nombres, donc le filtre
reste simple.

### Analyse d'erreur

Description originale de l'offre `aramsis_1` :

> Leader sur notre marché, nous recrutons un expert pour piloter nos nouveaux projets
> ambitieux. Au quotidien, vous manipulerez django, scala, fastapi, git pour extraire de la
> valeur de nos corpus textuels massifs. La connaissance de le scraping web fera la
> différence lors des entretiens.

Tokens obtenus :

```json
["leader", "marché", "recrutons", "expert", "piloter", "nouveaux", "projets", "ambitieux",
 "quotidien", "manipulerez", "django", "scala", "fastapi", "git", "extraire", "valeur",
 "corpus", "textuels", "massifs", "connaissance", "scraping", "web", "fera", "différence",
 "entretiens"]
```

Le nettoyage garde bien les compétences techniques importantes (`django`, `scala`, `fastapi`,
`git`, `scraping`, `web`) et supprime les mots vides (`de`, `la`, `nous`, `vous`, `un`,
`pour`, `au`). Ce n'est pas parfait : il reste des mots peu utiles pour la recommandation
comme `leader`, `fera` ou `différence`, qui ne sont pas des mots vides mais n'apportent pas
d'information métier. Comme je ne fais pas de lemmatisation, les verbes restent conjugués
(`recrutons`, `manipulerez`) au lieu d'être ramenés à leur forme de base. On note aussi une
faute dans la donnée source ("de le scraping"), que le tokeniseur ne corrige pas. Pour un
moteur basé sur les compétences ça reste acceptable, mais une liste de stop words métier
enlèverait un peu de bruit.

## Exercice 3

Cet exercice suit le cours : l'indexation TF-IDF reprend les formules de CI8 (recherche
d'information), et la recommandation par similarité cosinus vient de CI9.

### Détail d'un calcul (mot "python")

Je prends le mot "python" et l'offre `aramsis_4` où il apparaît une fois.

- N = 150 (nombre total d'offres).
- df = 24 (nombre d'offres qui contiennent "python").
- IDF = log(N / df) = log(150 / 24) = log(6.25) = 1.8326.
- Dans `aramsis_4`, tf = 1, donc TF-IDF = log(1 + tf) x IDF = log(2) x 1.8326
  = 0.6931 x 1.8326 = 1.2702.

C'est bien la valeur stockée dans `tfidf_index.json` pour `index["python"]["aramsis_4"]`.
J'utilise le logarithme naturel et l'IDF du cours, log(N / df), sans constante ajoutée.

### Analyse des résultats (Profil B)

Le Profil B (NLP Specialist) est "python", "transformers", "nlp", "pytorch", "regex". Top 3
obtenu :

```json
"Profil_B": [
  {"id_offre": "aramsis_147", "score": 0.3329},
  {"id_offre": "aramsis_58", "score": 0.3052},
  {"id_offre": "aramsis_13", "score": 0.2923}
]
```

Les descriptions brutes de ces trois offres :

- `aramsis_147` (Architecte Cloud) : "... vous manipulerez scikit-learn, pytorch, nlp, python
  pour extraire de la valeur de nos corpus textuels massifs ...". Contient pytorch, nlp,
  python.
- `aramsis_58` (Développeur Backend) : "... Stack technique exigée : transformers, pytorch,
  kubernetes, nlp, spark, flask ...". Contient transformers, pytorch, nlp.
- `aramsis_13` (Développeur Backend) : "... solutions basées sur transformers, python,
  mongodb, nlp, fastapi ...". Contient transformers, python, nlp.

Les recommandations sont pertinentes : chaque offre partage 3 des 5 compétences du profil, en
particulier "nlp" et "pytorch"/"transformers" qui sont les mots vraiment spécifiques au métier
visé. On voit aussi les limites du modèle. D'abord la compétence "regex" du profil n'apparaît
dans aucune offre, elle ne contribue donc jamais au score. Ensuite les titres des offres
(Architecte Cloud, Développeur Backend) ne reflètent pas le profil NLP : le moteur travaille
sur le contenu de la description, pas sur l'intitulé, ce qui est correct mais peut surprendre.
Enfin les scores restent autour de 0.30, ce qui est normal ici : les descriptions sont courtes
et contiennent beaucoup de mots non techniques, donc le cosinus entre un profil de 5 mots et un
document d'une vingtaine de tokens ne peut pas monter très haut.

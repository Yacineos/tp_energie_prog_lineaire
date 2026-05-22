# TP Ordonnancement de tâches — Compte Rendu

**Étudiants :** OUKKAL Yacine, ABAKAR Abdraman, RAHMANI Imen

**Date :** Mai 2026

---

## Utilisation de l'intelligence artificielle

Le modèle **Claude Sonnet 4.6** a été utilisé pour le code et pour la correction des fautes d'orthographe du présent document.

Voici des exemples de prompts utilisés :

1. *« Comment lire un fichier CSV en Python et stocker les données dans un dictionnaire ? »*
2. *« Explique-moi le principe d'un algorithme glouton appliqué à un problème d'ordonnancement. »*
3. *« Comment implémenter un voisinage de type swap de machine pour une recherche locale en Python ? »*
4. *« Comment calculer la consommation énergétique totale d'une machine qui alterne entre des phases d'activité et des phases de repos ? »*

---

## 1. Modélisation

### 1.1 Variables de décision, contraintes et objectifs

**Variables de décision :**
- Pour chaque opération `o` : la machine `m` sur laquelle elle est exécutée.
- Pour chaque opération `o` : le temps de début `start(o)`.
- Pour chaque machine `m` : les instants d'allumage et d'extinction.

**Contraintes :**

On exprime ensuite les contraintes en fonction des variables. On distingue les contraintes dures et les domaines de définition.

1. **Précédence** : les opérations d'un même job doivent être exécutées dans l'ordre. Si `o_i` et `o_{i+1}` appartiennent au même job, alors `end(o_i) ≤ start(o_{i+1})`.
2. **Non-chevauchement** : une machine ne peut traiter qu'une seule opération à la fois.
3. **Limite de temps machine** : le planning de chaque machine (y compris le *tear_down*) ne doit pas dépasser `end_time`.
4. **Compatibilité machine** : chaque opération ne peut être assignée qu'à une machine compatible.
5. **Allumage/extinction** : une machine doit être allumée (avec le temps de *set_up*) avant de traiter une opération.
6. **Domaines** : les temps de début sont des entiers positifs, les affectations machine sont des entiers correspondant aux machines compatibles.

**Objectifs :**
- Minimiser la consommation totale d'énergie.
- Minimiser le *makespan* (`Cmax` = temps de fin de la dernière tâche).
- Minimiser la somme des temps de complétion des jobs (`ΣCi`).

### 1.2 Fonction objectif agrégée

Comme vu en cours (slide 25), lorsqu'on a plusieurs objectifs, on peut se ramener à un seul objectif en faisant une **combinaison linéaire pondérée** des critères :

```
f(S) = α × Énergie_totale + β × Cmax + γ × ΣCi
```

Avec les poids choisis : `α = 0.5`, `β = 0.3`, `γ = 0.2`.

L'énergie a le poids le plus fort car c'est l'objectif principal de l'entreprise. Les poids sur le temps (`Cmax` et `ΣCi`) sont plus faibles mais permettent de départager des solutions de consommation énergétique similaire. En changeant ces poids, on peut générer différentes solutions de compromis (slide 25).

### 1.3 Évaluation d'une solution

**Solution réalisable** (slide 11 : une solution réalisable vérifie toutes les contraintes) : on calcule directement `f(S)`.

**Solution non réalisable :** comme vu dans la section 2.3 du support de cours, on peut rendre les contraintes « molles » en ajoutant une pénalité à la fonction objectif. Cela permet à la recherche locale de traverser des zones non réalisables pour atteindre de meilleures solutions :

```
eval(S) = f(S) + P × nb_violations
```

avec `P = 10^6` (pénalité forte, similaire à l'exemple du cours section 2.3 où `M = 2 × Σ d_ij`).

Les violations comptées sont :
- Opérations non planifiées.
- Violations de précédence.
- Dépassement du `end_time` d'une machine.

### 1.4 Instance sans solution réalisable

Considérons une instance avec :
- 1 job contenant 1 opération de durée 100 minutes.
- 1 seule machine avec `set_up_time = 10`, `tear_down_time = 10` et `end_time = 50`.

Le temps minimum nécessaire est `10 + 100 + 10 = 120 minutes > 50 minutes`. Il est donc impossible de réaliser cette opération avant la limite de temps. Aucune solution réalisable n'existe.

### 1.5 Classes implémentées

Les classes suivantes ont été complétées :
- `Operation` et `OperationScheduleInfo` : gestion des opérations, machines compatibles, planification.
- `Machine` : gestion de l'allumage/extinction, planification des opérations, calcul de l'énergie.
- `Job` : gestion des opérations d'un job avec contraintes de précédence.
- `Instance` : lecture des fichiers CSV, gestion des données.
- `Solution` : planification, vérification de faisabilité, évaluation, diagramme de Gantt.

Les tests implémentés :
- `test_machine.py` : tests du working time et de la consommation d'énergie.
- `test_job.py` : test du completion time.
- `test_solution.py` : tests d'initialisation et de planification, test_objective, test_evaluate.

Tous les tests passent avec succès (8/8).

---

## 2. Premières heuristiques

### 2.1 Algorithme Greedy (déterministe)

Comme défini en cours (slide 15, Definition 4), un algorithme constructif construit une seule solution par une suite de choix partiels et définitifs. Si à chaque itération on fait le choix local le plus avantageux, c'est un algorithme **glouton**.

**Notre algorithme glouton :** à chaque étape, parmi les opérations disponibles, on choisit la paire (opération, machine) qui a la **consommation d'énergie la plus faible**. On l'assigne immédiatement sans jamais revenir en arrière.

C'est glouton car à chaque étape, on fait le choix localement optimal (énergie minimale) sans considérer l'impact global. Comme le précise le cours, « les algorithmes gloutons sont souvent des heuristiques car le choix fait localement n'est pas toujours le meilleur si on considère le problème dans son ensemble » (section 1.3).

**Complexité :** O(N² × M) où N est le nombre total d'opérations et M le nombre de machines. À chaque étape (N étapes), on parcourt les opérations disponibles (au plus N) et leurs machines (au plus M). C'est polynomial par rapport à la taille de l'instance.

### 2.2 Algorithme NonDeterminist

C'est un algorithme non déterministe (Definition 3, slide 13) : il n'exécute pas la même séquence d'opérations à chaque exécution sur la même instance.

**Principe :** à chaque étape, on choisit aléatoirement une opération disponible et on l'assigne à une machine compatible choisie aléatoirement (similaire à l'Algorithme 1 du cours).

**Complexité :** O(N) pour N opérations. À chaque étape, le choix aléatoire est en O(1). C'est polynomial.

---

## 3. Recherche locale

Comme défini en cours (Definition 5, section 2.1), un algorithme de recherche locale part d'une solution et essaie de l'améliorer par des transformations successives. On se déplace dans l'espace des solutions vers une solution voisine.

### 3.1 Voisinages proposés

Comme indiqué dans le cours (section 2.1, point (b)), il faut définir un ou plusieurs voisinages de solution.

**Voisinage 1 — SwapMachineNeighborhood (changement de machine) :**
- Pour chaque opération planifiée, on essaie de la réassigner à une machine alternative compatible.
- **Taille :** O(N × M) — polynomiale.
- **Accessibilité :** non, ce voisinage ne modifie que l'affectation machine d'une opération à la fois, sans changer l'ordre des opérations sur chaque machine. Deux solutions ayant les mêmes affectations machines mais des ordres différents ne sont donc pas atteignables l'une depuis l'autre via ce seul voisinage.

**Voisinage 2 — SwapOrderNeighborhood (échange d'ordre) :**
- Pour chaque machine, on essaie d'échanger l'ordre de deux opérations consécutives sur cette machine.
- **Taille :** O(N) (nombre total d'opérations sur toutes les machines, moins une par machine) — polynomiale.
- **Accessibilité :** non, ce voisinage ne change que l'ordre local des opérations sur une même machine, sans modifier l'affectation des opérations aux machines. Les deux voisinages sont donc **complémentaires** : V1 explore l'axe « affectation machine », V2 l'axe « ordre des opérations ». C'est précisément pour cela que `BestNeighborLS` les combine, ce qui lui permet de visiter une plus grande partie de l'espace des solutions.

### 3.2 Algorithmes de recherche locale

Comme décrit en cours (section 2.1, point (b')), il faut aussi définir une stratégie de parcours pour chaque voisinage.

**FirstNeighborLocalSearch :**
- Solution initiale : `NonDeterminist`.
- Voisinage : `SwapMachineNeighborhood`.
- Stratégie : on « arrête l'exploration du voisinage dès qu'on trouve une solution meilleure que la solution courante » (cours section 2.1).
- Arrêt : aucun voisin améliorant (on atteint un optimum local, Definition 8) ou nombre max d'itérations atteint.

**BestNeighborLocalSearch :**
- Solution initiale : `NonDeterminist`.
- Voisinages : `SwapMachineNeighborhood` + `SwapOrderNeighborhood`.
- Stratégie : on « explore complètement le voisinage et renvoie la meilleure solution » (cours section 2.1).
- Arrêt : aucun voisin améliorant ou nombre max d'itérations atteint.

### 3.3 Comparaison des algorithmes

Les algorithmes ont été comparés sur les instances `jsp2` à `jsp5`, avec 5 exécutions pour les algorithmes non déterministes (on garde la meilleure solution, comme recommandé en cours section 2.2 : « on part de plusieurs solutions initiales différentes et on garde la meilleure solution trouvée »).

| Instance | Algorithme       | Objectif | Cmax | ΣCi  | Énergie  | Réalisable | Temps (s) |
|----------|------------------|----------|------|------|----------|------------|-----------|
| jsp2     | Greedy           | 640.48   | 354  | 2168 | 201.35   | Non        | 0.000     |
| jsp2     | NonDeterminist   | 551.51   | 257  | 1712 | 264.02   | Non        | 0.002     |
| jsp2     | FirstNeighborLS  | 550.67   | 257  | 1714 | 261.55   | Non        | 0.007     |
| jsp2     | BestNeighborLS   | **426.01** | **165** | **1234** | 259.42 | **Oui** | 1.977 |
| jsp3     | Greedy           | 678.30   | 390  | 2239 | 227.00   | Non        | 0.000     |
| jsp3     | NonDeterminist   | 654.18   | 273  | 2113 | 299.37   | Non        | 0.002     |
| jsp3     | FirstNeighborLS  | 649.38   | 271  | 2081 | 303.77   | Non        | 0.009     |
| jsp3     | BestNeighborLS   | **464.30** | **159** | **1332** | 300.40 | **Oui** | 2.070 |
| jsp4     | Greedy           | 869.36   | 449  | 3149 | 209.72   | Non        | 0.000     |
| jsp4     | NonDeterminist   | 650.29   | 272  | 2168 | 270.18   | Non        | 0.002     |
| jsp4     | FirstNeighborLS  | 626.11   | 257  | 2065 | 272.02   | Oui        | 0.007     |
| jsp4     | BestNeighborLS   | **489.01** | **187** | **1504** | 264.22 | **Oui** | 1.962 |
| jsp5     | Greedy           | 592.37   | 289  | 1979 | 219.73   | Non        | 0.000     |
| jsp5     | NonDeterminist   | 629.73   | 279  | 1996 | 293.65   | Non        | 0.002     |
| jsp5     | FirstNeighborLS  | 627.45   | 279  | 1987 | 292.70   | Non        | 0.005     |
| jsp5     | BestNeighborLS   | **453.69** | **174** | **1314** | 277.38 | **Oui** | 2.031 |


**Observations :**
- Le **Greedy** est le plus rapide mais produit les pires solutions (objectif le plus élevé) car son critère « énergie minimale » est trop myope : il optimise localement l'énergie sans considérer l'impact temporel des choix.
- Le **NonDeterminist** donne de meilleurs résultats grâce à la diversification (5 exécutions, on garde la meilleure).
- Le **FirstNeighborLS** améliore légèrement la solution initiale en temps très court (~10 ms). Bon compromis qualité/temps.
- Le **BestNeighborLS** est sans conteste le meilleur en qualité : réduction de **23 à 29 %** du score par rapport aux autres méthodes, et il produit des solutions **réalisables sur toutes les instances**. Sa contrepartie est le temps de calcul (~2 s par instance), dû à l'exploration complète des deux voisinages à chaque itération.

**Conclusion :** la recherche locale par exploration complète de deux voisinages complémentaires (`BestNeighborLS`) offre le meilleur compromis **qualité/réalisabilité** pour notre problème, au prix d'un temps de calcul plus élevé. Le fait que les **deux voisinages** soient choisis alternativement selon les itérations (parfois V1 = SwapMachine, parfois V2 = SwapOrder) confirme leur complémentarité. Pour aller plus loin, on pourrait introduire une métaheuristique comme le **recuit simulé** (cours section 2.2) pour sortir des minima locaux et explorer plus largement l'espace des solutions.

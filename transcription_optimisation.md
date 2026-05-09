# Transcription des 3 PDF — Optimisation

> Note : le texte ci-dessous reprend le contenu textuel des PDF fournis. Les images/figures présentes dans les documents sont remplacées par des descriptions textuelles.

---

# 1. TD1_Enonce.pdf

## Problème du sac à dos

### Description du problème

Supposons que l’on dispose d’un sac à dos et d’objets à transporter. Ces objets ont un poids et une valeur marchande. On souhaite maximiser la valeur totale transportée, tout en respectant le poids maximum pouvant être contenu dans le sac à dos.

### Exemple

Capacité : 30 kg

| Objet | Valeur | Poids |
|---:|---:|---:|
| 1 | 7 | 13 |
| 2 | 4 | 12 |
| 3 | 3 | 8 |
| 4 | 3 | 10 |

1. Quelles sont les variables de décision, l’objectif et les contraintes du problème ?
2. Solution réalisable/admissible  
   a. Proposer une solution non réalisable pour l’exemple  
   b. Supposons qu’on doit au minimum mettre un objet dans le sac. Proposer une instance pour laquelle il n’y a pas de solution réalisable
3. Proposer une méthode exacte pour résoudre le problème.  
   a. Quelle est sa complexité ?
4. Proposer une heuristique gloutonne qui donne toujours une solution réalisable  
   a. Quelle est sa complexité ?
5. Proposer un algorithme constructif non déterministe polynomial

---

# 2. Optimisation_Partie1_slides_2026.pdf

## Page 1

M2 MIAGE Systèmes d’information pour l’énergie  
Vassilissa Lehoux  
vassilissa.lehoux@naverlabs.com

## Page 2 — Informations générales — Partie optimisation

Mardi 21 avril :

- cours-TD : Rappels, algorithmes constructifs
- TP : Ordonnancement de tâches : Modélisation, premières heuristiques  
  → vous pouvez envoyer une première version (non notée) ou vos questions pour le vendredi 15 mai

Vendredi 22 mai :

- cours-TD : Recherche locale
- TP : Ordonnancement de tâches : Voisinage et recherche locale  
  → vous pouvez envoyer vos questions pour le vendredi 5 juin

Vendredi 12 juin :

- cours-TD : Révisions, retour, réponses aux questions
- TP : Ordonnancement de tâches : **À rendre pour le lundi 29 juin.**

## Page 3 — Informations générales — Notation

- Rapport
- Évaluation automatique du code  
  → ne pas changer les signatures de fonctions
- Évaluation manuelle du code

## Page 4 — Informations générales — Consignes pour l’utilisation de l’IA

- L’usage de l’IA est autorisée pour la partie code du TP, **mais pas pour le rapport**
- La charte de l’IA à l’UGA vous encourage à la sobriété pour des raisons environnementales
- L’an dernier, ceux qui se sont trop reposés dessus n’ont pas eu la moyenne
- Vous avez obligation d’indiquer ce pourquoi vous avez utilisé l’IA : génération de commentaires, de tests, écriture de certaines fonctions, débugage, etc.
- Vérifiez tout ce que l’IA vous écrit et itérez.
- Si l’IA vous propose un algorithme, vous devez trouver et citer les sources associées : article scientifique, manuel, etc.

## Page 5 — Informations générales — Notation — Consignes pour le TP

- Python 3.12, `requirement.txt` (**pip freeze**)
- Code sur GitHub ou sous forme d’archive zip
- Réponses aux questions de l’énoncé dans un **fichier séparé**. Références au code quand approprié : fonctions supplémentaires.
- Code commenté et **testé**  
  → certains tests sont obligatoires, mais je suggère d’en mettre plus.
- Noms de variables explicites, fonctions/méthodes de taille limitée, etc.
- **Solutions trouvées pour chaque instance** : les exporter au format csv

## Page 6 — Notion d’optimisation

Notion d’optimisation

## Page 7 — Exemple de problème d’optimisation

### Problème

On dispose de plusieurs équipements de production d’électricité : une centrale à charbon, une centrale au gaz et une centrale photovoltaïque. On veut déterminer combien d’électricité produire avec chaque centrale de sorte que la demande soit satisfaite, que l’on respecte la quantité maximale que peut produire chaque centrale et que l’impact environnemental, la production de CO₂, soit le plus faible possible.

## Page 8 — Exemple de problème d’optimisation

### Problème

On dispose de plusieurs équipements de production d’électricité : une centrale à charbon, une centrale au gaz et une centrale photovoltaïque. On veut déterminer combien d’électricité produire avec chaque centrale de sorte que la demande soit satisfaite, que l’on respecte la quantité maximale que peut produire chaque centrale et que l’impact environnemental, la production de CO₂, soit le plus faible possible.

| Centrale | g de CO₂ par kWh | Énergie maximale produite par jour en kWh |
|---|---:|---:|
| Charbon | 1060 | 20000 |
| Gaz | 420 | 7000 |
| Solaire | 60 | 3000 |

Demande pour 20K foyers par jour : 15000 kWh

## Page 9 — Exemple de problème d’optimisation

### Instance

| Centrale | g de CO₂ par kWh | Énergie maximale produite par jour en kWh |
|---|---:|---:|
| Charbon | 1060 | 20000 |
| Gaz | 420 | 7000 |
| Solaire | 60 | 3000 |

Demande pour 20K foyers par jour : 15000 kWh

- **variables** :
- **fonction objectif** :
- **contraintes** :

## Page 10 — Exemple de problème d’optimisation

### Instance

| Centrale | g de CO₂ par kWh | Énergie maximale produite par jour en kWh |
|---|---:|---:|
| Charbon | 1060 | 20000 |
| Gaz | 420 | 7000 |
| Solaire | 60 | 3000 |

Demande pour 20K foyers par jour : 15000 kWh

- **variables** : `c`, `g` et `s` sont les productions d’énergie
- **fonction objectif** :  
  `f(c, g, s) = 1060c + 420g + 60s`
- **contraintes** :

```text
c ≤ 20000  # énergie max centrale à charbon
g ≤ 7000   # énergie max centrale au gaz
s ≤ 3000   # énergie max centrale solaire
c + g + s ≥ 15000  # la demande est satisfaite
c, g, s ≥ 0  # on produit des quantités positives
```

## Page 11 — Exemple de problème d’optimisation

### Formulation mathématique

```text
min f(c, g, s) = 1060c + 420g + 60s

sous contraintes (s. c.)

c ≤ 20000
g ≤ 7000
s ≤ 3000
c + g + s ≥ 15000
c, g, s ≥ 0
```

**Définition**  
Une solution réalisable vérifie toutes les contraintes.

- `s0 = (c0, g0, s0) = (0, 0, 15000)` n’est pas réalisable.
- `s1 = (c1, g1, s1) = (15000, 0, 0)` est réalisable.

**Définition**  
Une solution optimale est réalisable et sa valeur est optimale pour la fonction objectif, min ou max.

- `s* = (c*, g*, s*) = (5000, 7000, 3000)` est optimale.
- `f(c*, g*, s*) = 1060c* + 420g* + 60s* = 8420` est optimale.

## Page 12 — Formuler un problème d’optimisation

1. Trouver les variables de décision : déterminer leurs valeurs est le but de l’optimisation.
2. Trouver les contraintes à respecter et les exprimer en fonction des variables. **Ne pas oublier les domaines de définition** : est-ce qu’on cherche des valeurs entières, positives, continues, etc. ?
3. Exprimer la fonction objectif en fonction des variables.

## Page 13 — Résolution

**Définition**  
Un algorithme qui renvoie toujours une/les solution/s optimale/s est un algorithme exact.

**Définition**  
Un algorithme qui renvoie une/des solution/s réalisables, mais pas forcément optimale/s est une heuristique.

**Définition**  
Un algorithme est déterministe s’il exécute exactement la même séquence d’opérations à chaque fois qu’on lui soumet la même instance. Il est non déterministe sinon.

## Page 14 — Exemples — Algorithme non déterministe

### Élément pris au hasard dans une liste

**Input** : `L`, liste d’entiers  
**Output** : un nombre de la liste tiré au hasard

```text
index = random(1, len(L))  ▷ len(L) est la taille de L
return L[index]
```

## Page 15 — Algorithmes constructifs

**Définition**  
Un algorithme constructif construit en général une seule solution par une suite de choix partiels et définitifs. Si, à chaque itération, l’algorithme essaie de faire le choix local le plus avantageux, on parle d’algorithme glouton.

## Page 16 — Exemple d’algorithme constructif

Proposer un algorithme constructif pour le problème des centrales.

**Input** : Demande `D`  
**Input** : Liste `Emax` des productions max des centrales  
**Input** : Liste `w` des quantités en g de CO₂ par kWh des centrales  
**Output** : La valeur `v` de l’objectif, la consommation de chaque centrale `e = [e1, e2, ..., e_len(Emax)]`

## Page 17 — Exemple d’algorithme glouton

### Solution optimale au problème des centrales

**Input** : Demande `D`  
**Input** : Liste `Emax` des productions max des centrales  
**Input** : Liste `w` des quantités en g de CO₂ par kWh des centrales  
**Output** : La valeur `v` de l’objectif, la consommation de chaque centrale `e = [e1, e2, ..., e_len(Emax)]`

```text
I = {1, 2, ..., len(Emax)}
Trier Emax, w et I par ordre croissant de w
d, e, v, i = 0

while d < D and i ≤ len(Emax) do
    d = d + min{Emax[i], D − d}
    e[i] = min{Emax[i], D − d}
    v = v + w[i] × e[i]
    i = i + 1

Trier e, I par I croissant
return v, e
```

## Page 18 — Complexité algorithmique

**Rappel :**  
`f(x) = O(g(x))` quand `x → ∞` si et seulement s’il existe une constante positive `M` et une valeur `x0` telles que :

```text
|f(x)| ≤ M g(x) ∀x ≥ x0
```

**Définition**  
La taille d’une instance `I` est le nombre de bits de sa représentation binaire.

**Exemple :**

- taille d’un entier `n` :
- tableau avec `m` entiers `e1, e2, ..., em` :

## Page 19 — Complexité algorithmique

**Rappel :**  
`f(x) = O(g(x))` quand `x → ∞` si et seulement s’il existe une constante positive `M` et une valeur `x0` telles que :

```text
|f(x)| ≤ M g(x) ∀x ≥ x0
```

**Définition**  
La taille d’une instance `I` est le nombre de bits de sa représentation binaire.

**Exemple :**

- taille d’un entier `n` : `⌊log2(n)⌋ + 1 = O(log(n))`
- tableau avec `m` entiers `e1, e2, ..., em` :

## Page 20 — Complexité algorithmique

**Rappel :**  
`f(x) = O(g(x))` quand `x → ∞` si et seulement s’il existe une constante positive `M` et une valeur `x0` telles que :

```text
|f(x)| ≤ M g(x) ∀x ≥ x0
```

**Définition**  
La taille d’une instance `I` est le nombre de bits de sa représentation binaire.

**Exemple :**

- taille d’un entier `n` : `⌊log2(n)⌋ + 1 = O(log(n))`
- tableau avec `m` entiers `e1, e2, ..., em` : `O(m max_i log(e_i))`

## Page 21 — Complexité algorithmique

**Définition**  
La complexité, dans le pire cas, d’un algorithme est le nombre d’opérations effectuées lors de son exécution dans le pire cas.

- On peut compter les opérations sur les bits ou les opérations élémentaires : `+`, `−`, `×`, divisions, comparaisons.

**Définition**  
Si `f(x) = O(P(x))` où `P` est un polynôme à coefficients positifs, on dit que `f` est **polynomiale** de `x`.

- `f(x) = O(x)` : `f` est **linéaire** de `x`
- `f(x) = O(x²)` : `f` est **quadratique** de `x`

Si `f(x) = O(exp(P(x)))` où `P` est un polynôme à coefficients positifs, on dit que `f` est **exponentielle** de `x`.

Si `f(x) = O(log(P(x)))` où `P` est un polynôme à coefficients positifs, on dit que `f` est **logarithmique** de `x`.

## Page 22 — Complexité algorithmique

### Un élément est-il dans une liste ?

**Input** : `a1, a2, ..., an` entiers, la liste, et `a`, l’élément à comparer  
**Output** : vrai si `a` est dans la liste, faux sinon

```text
for i = 1 to n do
    if ai == a then
        return vrai
return faux
```

## Page 23 — Complexité algorithmique

### Un élément est-il dans une liste ?

**Input** : `a1, a2, ..., an` entiers, la liste, et `a`, l’élément à comparer  
**Output** : vrai si `a` est dans la liste, faux sinon

```text
for i = 1 to n do
    if ai == a then
        return vrai
return faux
```

Dans le pire cas, l’élément n’est pas dans la liste. On fait `n` comparaisons entre les `ai`. La taille de l’instance est `O(n max_i log(ai))`. La complexité est polynomiale.

## Page 24 — Multi-objectif

En multi-objectif, on veut en général obtenir un ensemble de solutions de compromis entre les différents critères. Pour ça, on cherche des solutions qui ne sont pas **dominées**, c’est-à-dire pas moins bonnes qu’une autre sur tous les critères.

**Description de l’image :** un graphique illustre des solutions dans un espace à deux critères/objectifs. Certaines solutions forment un front de compromis non dominé : aucune d’elles n’est meilleure que les autres sur tous les critères simultanément. D’autres points sont dominés car il existe au moins une autre solution meilleure ou égale sur tous les critères et strictement meilleure sur au moins un critère.

## Page 25 — Multi-objectif

Si on a plusieurs objectifs, on peut se ramener à un objectif en **agrégeant** les critères. On crée un seul objectif qui est une **combinaison linéaire des critères**.

### Exemple pour le problème des centrales

Supposons que l’on souhaite maintenant optimiser l’impact environnemental **et** le coût total de la production. On associe à chaque centrale un coût de production `cc`, `cg` et `cs`.

On aurait donc une deuxième fonction objectif :

```text
g(c, g, s) = cc c + cg g + cs s
```

La fonction agrégée s’écrirait :

```text
h(c, g, s) = wf f(c, g, s) + wg g(c, g, s)
```

- Changer les poids `wf` et `wg` peut permettre de générer différentes solutions.

## Page 26 — Multi-objectif

Si on agrège les critères, on obtiendra une des solutions optimales sur l’enveloppe convexe des solutions du problème multi-critère.

```text
h = w1 c1 + w2 c2
```

**Description de l’image :** un nuage de points représente des solutions selon deux critères `c1` et `c2`. Une droite correspondant à une combinaison linéaire pondérée des critères est dessinée. Le schéma montre que l’optimisation par agrégation linéaire permet d’atteindre des solutions situées sur l’enveloppe convexe du front de solutions, mais peut ne pas trouver certaines solutions non dominées situées dans des zones non convexes.

---

# 3. OptimisationLocale_MIAGE_Energie.pdf

# Support de cours — M2 MIAGE — Systèmes d’information pour l’énergie

Vassilissa Lehoux

## 1. Notion d’optimisation

Dans de nombreuses applications, on peut avoir besoin de trouver des solutions performantes à des problèmes particuliers. Par exemple, si on dispose de plusieurs équipements de production d’électricité : une centrale à charbon, une centrale au gaz et une centrale photovoltaïque, on peut vouloir déterminer combien d’électricité produire avec chaque centrale de sorte que la demande soit satisfaite, que l’on respecte la quantité maximale que peut produire chaque centrale et que l’impact environnemental soit le plus faible possible.

Pour ce problème, le but est de minimiser l’impact environnemental, par exemple la quantité de CO₂ produite. On parle de critère d’optimisation. Les variables de décision, dont on peut choisir les valeurs pour répondre au problème, sont les quantités d’énergie produites par les 3 centrales. Une solution au problème est donc une valeur pour chacune de ces 3 variables.

On est soumis à des contraintes : la quantité totale d’énergie produite doit être supérieure à la demande, on ne peut produire au maximum qu’une certaine quantité avec chaque centrale. Si une solution vérifie cette contrainte, on dit qu’elle est réalisable. Une solution réalisable telle que l’impact environnemental soit minimal est appelée solution optimale.

## 1.1 Modèle mathématique

Toujours pour l’exemple très simplifié de production d’électricité, supposons que l’impact environnemental est la quantité de CO₂ produite et que nous avons les données suivantes :

| Centrale | g de CO₂ par kWh | Énergie maximale produite par jour en kWh |
|---|---:|---:|
| Charbon | 1060 | 20000 |
| Gaz | 420 | 7000 |
| Solaire | 60 | 3000 |

Demande pour 20K foyers par jour : 15000 kWh

Ces données sont appelées instance du problème d’optimisation.

Pour exprimer le problème avec un modèle mathématique, on va :

- nommer les variables : `c`, `g` et `s` sont les productions d’énergie par la centrale à charbon, la centrale à gaz et la centrale solaire respectivement ;
- exprimer le critère d’optimisation en fonction des variables : écrire la fonction objectif.

```text
f(c, g, s) = 1060c + 420g + 60s
```

- exprimer les contraintes en fonction des variables :

```text
c ≤ 20000  # énergie maximale produite par la centrale à charbon
g ≤ 7000   # énergie maximale produite par la centrale au gaz
s ≤ 3000   # énergie maximale produite par la centrale solaire
c + g + s ≥ 15000  # la demande est satisfaite
c, g, s ≥ 0  # on produit des quantités positives
```

On obtient la formulation complète du problème :

```text
min f(c, g, s)

sous contraintes (s. c.)

c ≤ 20000
g ≤ 7000
s ≤ 3000
c + g + s ≥ 15000
c, g, s ≥ 0
```

La solution `(c, g, s) = (0, 0, 15000)` n’est pas réalisable.  
La solution `(c, g, s) = (15000, 0, 0)` est réalisable, mais elle n’est pas optimale.  
La solution `(c, g, s) = (5000, 7000, 3000)` est optimale.  
La valeur optimale de la fonction objectif est 8420 kg de CO₂.

## 1.2 Méthodologie

Marche à suivre pour formuler un problème d’optimisation :

1. Lire l’énoncé attentivement.
2. Trouver les variables : déterminer leurs valeurs est le but de l’optimisation.
3. Trouver les contraintes à respecter et les exprimer en fonction des variables. Ne pas oublier les domaines de définition : est-ce qu’on cherche des valeurs entières, positives, continues, etc. ?
4. Exprimer la fonction objectif en fonction des variables.

## 1.3 Résolution

**Definition 1.** Un algorithme qui trouve les, ou une, solutions optimales est appelé algorithme exact.

**Definition 2.** Un algorithme qui trouve une ou des solutions réalisables mais pas nécessairement optimales s’appelle une heuristique. Certaines heuristiques peuvent être arbitrairement mauvaises, aussi loin qu’on le souhaite de la solution optimale. D’autres peuvent avoir des garanties de performance.

Par exemple, on parle de garantie de performance si pour toutes les instances `I` d’un problème d’optimisation à minimiser on a :

```text
f(sol(I)) ≤ K f(opt(I))
```

où `f` est la fonction objectif, `sol(I)` est la solution retournée par l’heuristique, `opt(I)` est une solution optimale, donc `f(opt(I))` est la valeur optimale de la fonction objectif, et `K` est une constante supérieure à 1.

**Definition 3.** Un algorithme est déterministe s’il exécute exactement la même séquence d’opérations à chaque fois qu’on lui soumet la même instance. Il est non déterministe sinon.

L’Algorithme 1 est un exemple d’algorithme non déterministe.

### Algorithm 1 — Exemple d’algorithme non déterministe — Élément pris au hasard dans une liste

**Input** : `L`, liste d’entiers  
**Output** : un nombre de la liste tiré au hasard

```text
index = random(1, len(L))  ▷ len(L) est la taille de L
return L(index)
```

Plus spécifiquement pour les problèmes d’optimisation, on parle souvent d’algorithmes qui permettent d’obtenir une ou plusieurs solutions : heuristiques ou méthodes exactes.

**Definition 4.** Un algorithme constructif construit en général une seule solution par une suite de choix partiels et définitifs. Si à chaque itération, l’algorithme essaie de faire le choix local le plus avantageux, on parle d’algorithme glouton.

L’Algorithme 2 est un exemple d’algorithme glouton optimal. Cependant, les algorithmes gloutons sont souvent des heuristiques car le choix fait localement, par exemple la valeur d’une des variables, n’est pas toujours le meilleur si on considère le problème dans son ensemble.

### Algorithm 2 — Exemple d’algorithme glouton — Solution optimale au problème des centrales

**Input** : Demande `D`, nombre réel  
**Input** : Liste des productions maximales `Emax` des centrales, liste de réels  
**Input** : Liste des quantités en grammes de CO₂ par kWh `w` des centrales, liste de réels  
**Output** : La valeur `v` de l’objectif, la consommation de chaque centrale `e = [e1, e2, ..., e_len(Emax)]`

```text
I = {1, 2, ..., len(Emax)}
Trier Emax, w et I par ordre croissant de w
d, e, v, i = 0

while d < D and i ≤ len(Emax) do
    d = d + min{Emax[i], D − d}
    e[i] = min{Emax[i], D − d}
    v = v + w[i] × e[i]
    i = i + 1

Trier e, I par I croissant
return v, e
```

**Definition 5.** Un algorithme qui part d’une solution et essaie de l’améliorer par des transformations successives s’appelle un algorithme de recherche locale. On parlera plus en détail de ces algorithmes dans la Section 2.

## 1.4 Complexité algorithmique

La complexité d’un algorithme est une mesure de son efficacité, soit en termes de nombre d’opérations, des opérations élémentaires comme l’addition ou la comparaison de deux nombres ou de deux bits, soit en termes de mémoire utilisée.

Comme plus une instance est grande, plus l’algorithme risque d’utiliser de mémoire ou d’opérations, on compare le nombre d’opérations ou la mémoire utilisée à la taille de l’instance, c’est-à-dire la taille des données fournies en entrée à l’algorithme.

**Definition 6.** La taille d’une instance `I` est le nombre de bits de sa représentation binaire.

Si on reprend l’exemple d’un nombre entier `n`, le nombre de bits nécessaires à le représenter est :

```text
⌊log2(n)⌋ + 1
```

mais en général on s’intéresse plus à l’ordre de grandeur qu’à la valeur exacte. Donc `O(log(n))`.

**Rappel :**  
`f(x) = O(g(x))` quand `x → ∞` si et seulement s’il existe une constante positive `M` et une valeur `x0` telles que :

```text
|f(x)| ≤ M g(x) ∀x ≥ x0
```

La taille complète de l’instance est donc la somme des tailles de ses éléments.

**Definition 7.** Si `f(x) = O(P(x))` où `P` est un polynôme à coefficients positifs, on dit que `f` est polynomiale de `x`. Si `f(x) = O(exp(P(x)))` où `P` est un polynôme à coefficients positifs, on dit que `f` est exponentielle de `x`.

Toutes les opérations basiques : addition, soustraction, multiplication, division, comparaison, sur les entiers demandent un nombre polynomial d’opérations sur les bits par rapport à la taille de l’instance, les deux entiers en entrée. On s’en sert donc souvent directement lorsque l’on veut compter le nombre d’opérations effectuées, plutôt que d’utiliser le nombre d’opérations bit à bit directement.

On s’intéresse en général à la complexité dans le pire cas : le cas où l’algorithme utilisera le plus d’opérations ou de mémoire, même s’il existe d’autres types de complexités, par exemple en moyenne. Dans ce cours, on se focalisera surtout sur le nombre d’opérations.

## 1.4.1 Exemples simples

### Deux algorithmes à nombre constant d’opérations

Dans l’Algorithme 3, la taille de l’instance est `O(m × log(max_i=1,2,...,m(ai)))`. Le nombre d’opérations est `O(m)`, donc l’algorithme est polynomial.

### Algorithm 3 — Calcul du maximum d’un ensemble d’entiers

**Input** : `a1, a2, ..., am` entiers  
**Output** : `max_i=1,2,...,m ai`

```text
max = a1
for i = 2 to m do
    if ai ≥ max then
        max = ai
return max
```

### Algorithm 4 — Suite de Fibonacci

**Input** : `n`, entier positif  
**Output** : `n`ième élément de la suite de Fibonacci

```text
if n = 0 then
    return 0
if n = 1 then
    return 1

prev2 = 0
prev1 = 1

for i = 2 to n do
    cur = prev1 + prev2
    prev2 = prev1
    prev1 = cur

return cur
```

Dans l’algorithme 4, on effectue `O(n)` additions, donc l’algorithme est exponentiel en temps : la taille de l’instance est `log(n)`.

### Nombre variable d’opérations

### Algorithm 5 — Un élément est-il dans une liste ?

**Input** : `a1, a2, ..., am` entiers, la liste, et `a`, l’élément à comparer  
**Output** : vrai si `a` est dans la liste, faux sinon

```text
for i = 1 to n do
    if ai == a then
        return vrai
return faux
```

Dans l’Algorithme 5, la taille de l’instance est :

```text
O(m × log(max_i=1,2,...,m(ai)) + log(a))
```

Dans le pire cas, on parcourt toute la liste. Le nombre d’opérations est `O(m)`, donc l’algorithme est polynomial. Dans le meilleur cas, on ne fait qu’une opération.

## 1.5 Revenir au mono-objectif en cas de multiples objectifs

Pour optimiser plusieurs objectifs, on peut utiliser une technique dite de l’agrégation de critères. Au lieu d’optimiser les objectifs simultanément pour obtenir plusieurs solutions de compromis entre les critères, on cherche une seule solution qui optimise une fonction objectif obtenue en faisant la somme pondérée des différents critères.

On considère l’exemple précédent de production d’énergie. Supposons que l’on souhaite maintenant optimiser l’impact environnemental et le coût total de la production. On associe à chaque centrale un coût de production `cc`, `cg` et `cs`. On aurait donc une deuxième fonction objectif :

```text
g(c, g, s) = cc c + cg g + cs s
```

La fonction agrégée s’écrirait :

```text
h(c, g, s) = wf f(c, g, s) + wg g(c, g, s)
```

Changer les poids `wf` et `wg` peut permettre de générer différentes solutions.

## 2. Espace des solutions

L’espace des solutions contient l’ensemble des solutions, admissibles ou non, du problème. Sa taille est bien souvent très grande par rapport à la taille de l’instance du problème.

Considérons l’exemple du problème du sac à dos. On dispose d’un sac à dos et de `n` objets à transporter. Ces objets ont un poids `wi` et une valeur `vi`, un prix. On souhaite maximiser la valeur totale transportée, tout en respectant le poids maximum `Wmax` pouvant être contenu dans le sac à dos.

Le nombre de solutions réalisables est le nombre d’ensembles d’objets différents qui vérifient la contrainte de poids. Dans le pire cas, tous les ensembles d’objets vérifient la contrainte. Il y en a donc `2^n`, au maximum. L’espace des solutions admissibles est donc de taille exponentielle de la taille de l’instance.

Si on veut proposer des algorithmes rapides, avec un nombre d’opérations polynomial de la taille de l’instance dans le pire cas, il faut donc éviter d’énumérer toutes les solutions possibles pour trouver la meilleure.

## 2.1 Se déplacer dans l’espace des solutions avec la recherche locale

Un algorithme de recherche locale tente à chaque itération d’améliorer la solution courante en se déplaçant dans l’espace des solutions vers une solution voisine, on transforme la solution en sa voisine. On parle de descente.

L’algorithme s’arrête s’il ne peut plus améliorer la solution courante ou si un autre critère d’arrêt est réalisé.

En pratique, il faut donc :

(a) Avoir une solution initiale à améliorer au début de l’algorithme, par exemple construite à l’aide d’une heuristique constructive.  
(b) Avoir défini un ou plusieurs voisinages de solution.  
(c) Avoir défini le critère d’arrêt.

On peut aussi explorer l’espace des solutions à partir d’un ensemble de solutions courantes que l’on veut améliorer. On peut dans ce cas avoir des critères supplémentaires par rapport à la qualité des solutions pour améliorer l’ensemble comme la diversité des solutions, elles sont éloignées les unes des autres dans l’espace des solutions.

Reprenons l’exemple du problème de sac à dos. On représente une solution `x` par l’ensemble des éléments `sx` placés dans le sac. On pourrait dire qu’une solution `y` est voisine d’une solution `x` si on peut obtenir `y` à partir de `x` en retirant un objet de `x` et en lui ajoutant un autre objet, à condition que la contrainte de poids maximum soit respectée, c’est-à-dire :

```text
sy = (sx \ {i}) ∪ {j}
```

où :

```text
i ∈ sx et j ∉ sx
```

Avec cette définition de voisinage, plusieurs solutions sont voisines d’une solution `x`, il y en a :

```text
|sx| × (n − |sx|)
```

Il faut donc modifier le point (b) de la liste :

(b’) Avoir défini un ou plusieurs voisinages de solution. Avoir défini une stratégie de parcours pour chaque voisinage.

De nombreuses méthodes de parcours de voisinage sont possibles, mais on ne va citer que les deux plus courantes :

- arrêter l’exploration du voisinage dès qu’on trouve une solution meilleure que la solution courante ;
- explorer complètement le voisinage et renvoyer la meilleure solution.

On pourra faire une exploration complète si le voisinage d’une solution est petit, par exemple dans le pire cas un polynôme de degré 1 de taille de la solution courante, et si l’évaluation d’une solution, le calcul de la fonction objectif, est rapide. Sinon, on fera une exploration partielle. Dans ce cas, l’algorithme d’exploration pourra être aléatoire.

Comme on cherche toujours une solution meilleure dans le voisinage de la solution courante pour passer à l’itération suivante, on peut tomber dans un minimum local, ou un maximum local si on veut maximiser la fonction objectif.

**Definition 8.** Une solution `x` atteint un optimum local pour un voisinage `V` si c’est la meilleure solution de `V(x)`.

### Figure 1 — Valeurs de la fonction objectif à minimiser pour un ensemble de solutions

**Description de l’image :** la figure représente une courbe ou un paysage de valeurs de fonction objectif sur un ensemble de solutions. Comme l’objectif est à minimiser, un creux local correspond à un minimum local : la solution est meilleure que ses voisines, mais pas forcément meilleure que toutes les solutions. Un autre creux plus bas représente le minimum global, c’est-à-dire la meilleure solution de tout l’espace de recherche.

Une solution optimale localement n’est pas toujours optimale globalement, sur tout l’espace des solutions. La Figure 1 montre pour un exemple fictif la valeur prise par la fonction objectif pour les différentes solutions de l’espace des solutions, elle doit être minimisée. On y voit un minimum local et un minimum global.

### Algorithm 6 — Pseudo-code recherche locale, recherche exhaustive d’un voisinage V

**Input** : `s`, solution initiale  
**Output** : une solution

```text
while not critère d’arrêt do
    for s′ ∈ V(S) do
        if f(s′) < f(s) then
            s = s′
return s
```

## 2.2 Sortir des minima locaux

D’autres types d’heuristiques peuvent être utilisées pour parcourir l’espace des solutions sans rester coincé dans un minimum local. Nous allons évoquer le plus connu.

**Definition 9.** Une métaheuristique est une méthode générique pour construire des heuristiques pour des problèmes d’optimisation. Une métaheuristique peut être adaptée à de nombreux problèmes différents à la condition que certaines de ces composantes soient définies pour chaque problème.

Les métaheuristiques sont souvent des méthodes de recherche locales modifiées pour s’échapper des optima locaux. À chaque itération, une solution, ou un ensemble de solutions sont transformées pour obtenir une nouvelle solution ou un nouvel ensemble de solutions, mais qui ne sont pas nécessairement meilleures que celles de l’itération précédente.

Il existe de nombreuses métaheuristiques mais nous allons juste illustrer le concept sur un exemple : le recuit simulé.

Le recuit simulé fonctionne de façon presque identique à la recherche locale classique. On a une seule solution courante dont on explore le voisinage ou les voisinages de façon aléatoire pour trouver la solution suivante à chaque itération.

Lors de l’exploration du voisinage, la stratégie de transformation de la solution courante est la suivante :

- si la solution que l’on évalue dans le voisinage est meilleure que la solution courante, on l’accepte comme nouvelle solution courante ;
- si la solution que l’on évalue est moins bonne, on l’accepte avec une certaine probabilité qui décroit avec le nombre d’itérations.

Lorsque la probabilité d’acceptation est suffisamment basse, on arrête la recherche. On peut donc, surtout au début de la recherche, accepter des solutions moins bonnes que la solution courante pour essayer de sortir des minima locaux. Mais il n’y a pas de garantie d’y arriver ! On pourra aussi rester plusieurs, voire de nombreuses, itérations sans changer de solution courante.

On peut donc ajouter des critères d’arrêt supplémentaires comme un nombre maximal d’itérations et un nombre maximal d’itérations sans amélioration. La solution classique proposée pour améliorer la qualité des solutions retournée est de faire plusieurs descentes : on part de plusieurs endroits différents dans l’espace des solutions, de plusieurs solutions initiales différentes, et on garde la meilleure solution trouvée sur l’ensemble des exécutions.

## 2.3 Différents types de contraintes

Dans certains cas, tout ou partie du voisinage d’une solution est composé de solutions non réalisables. Pour sortir d’un minimum local, ou simplement atteindre une nouvelle partie de l’espace des solutions à partir de la solution courante, il peut être nécessaire, ou bien plus rapide, de passer par une ou plusieurs solutions non réalisables.

Pour permettre ce type de digressions, une possibilité est de remplacer les contraintes dures par des contraintes molles. On dira qu’une contrainte est molle si on peut la transgresser moyennant une pénalité au niveau de la fonction objectif.

Prenons un exemple. Considérons que l’on doive livrer un ensemble de clients `{1, 2, ..., n}` dans une plage de `T = 2h` avec un seul véhicule. On connait les durées de trajet entre chaque client, `t_i,j` entre les clients `i` et `j`, et les distances associées `d_i,j`. On veut servir l’ensemble des clients, et minimiser la distance totale du parcours.

On choisit de représenter les solutions par des permutations de l’ensemble des visites, donc contenant toujours tous les clients. On peut par exemple dans ce cas avoir `x_i,j ∈ {0,1}` comme variable de décision, indiquant si le client `i` est après le client `j` dans la permutation.

La fonction objectif est donc :

```text
f(x) = Σ_i,j x_i,j d_i,j
```

On a défini comme voisinage un échange de deux visites parmi les `n` visites de la permutation. Il est possible que de nombreuses solutions soient non-admissibles si les clients sont un peu éloignés. Dans ce cas, les différentes zones de l’espace de solutions où les solutions sont admissibles peuvent être séparées.

On peut choisir dans ce cas de rendre molle la contrainte de durée de trajet pour que toutes les solutions deviennent admissibles. On changera dans ce cas la fonction objectif pour ajouter une pénalité de violation de contrainte.

Par exemple :

```text
f(x) = Σ_i,j x_i,j d_i,j + M max{Σ_i,j x_i,j t_i,j − T, 0}
```

avec :

```text
M = 2 Σ_i,j d_i,j
```

On peut dans ce cas se permettre de démarrer la recherche avec une solution prise au hasard : la fonction objectif sera toujours meilleure pour les solutions admissibles et les améliorations successives les favoriseront.

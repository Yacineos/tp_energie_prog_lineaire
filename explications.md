# Explications détaillées du code — Pour nous (les étudiants)

**Ce fichier explique tout ce qui a été fait dans le TP, fichier par fichier, pour qu'on comprenne bien le code.**

---

## Table des matières
1. [Vue d'ensemble du projet](#vue-densemble)
2. [Les classes du package `instance`](#package-instance)
3. [La classe `Solution`](#classe-solution)
4. [Les heuristiques constructives](#heuristiques)
5. [Les voisinages](#voisinages)
6. [La recherche locale](#recherche-locale)
7. [Les tests](#tests)
8. [Le script de comparaison](#comparaison)
9. [Comment lancer le code](#lancer-le-code)

---

## Vue d'ensemble {#vue-densemble}

Le projet résout un problème d'**ordonnancement de tâches** (Job Shop Scheduling) :
- On a des **jobs** (tâches), chaque job a plusieurs **opérations** à faire dans l'ordre.
- Chaque opération peut être faite sur plusieurs **machines**, avec un temps et une énergie différents selon la machine.
- Les machines ont un temps d'allumage (*set_up*) et d'extinction (*tear_down*), et une durée max d'utilisation.
- On veut minimiser l'énergie + le temps total.

### Structure des fichiers

```
src/scheduling/
├── instance/           # Les classes de données (Operation, Machine, Job, Instance)
│   ├── operation.py    # Une opération d'un job
│   ├── machine.py      # Une machine de l'usine
│   ├── job.py          # Un job (= ensemble d'opérations ordonnées)
│   └── instance.py     # L'instance complète (lit les CSV)
├── solution.py         # La solution (planning complet)
├── optim/
│   ├── heuristics.py   # Classe mère des heuristiques
│   ├── constructive.py # Greedy + NonDeterminist
│   ├── neighborhoods.py # Les 2 voisinages
│   └── local_search.py  # Les 2 algos de recherche locale
├── tests/              # Les tests unitaires
└── compare.py          # Script de comparaison des algos
```

---

## Package `instance` {#package-instance}

### `operation.py` — La classe Operation

C'est la brique de base. Une opération c'est :
- Un **ID d'opération** et un **ID de job**.
- Une liste de **machines possibles** avec pour chacune : `(durée, énergie)`. Stocké dans `_machine_options` (un dictionnaire).
- Des **prédécesseurs** et **successeurs** (les opérations avant/après dans le même job).
- Des **infos de planification** (`OperationScheduleInfo`) : machine choisie, heure de début, durée, énergie.

**Points importants :**
- `is_ready(at_time)` : vérifie que tous les prédécesseurs sont finis avant `at_time`. C'est comme ça qu'on respecte l'ordre des opérations dans un job.
- `schedule(machine_id, at_time)` : planifie l'opération. Crée un `OperationScheduleInfo` avec la durée et l'énergie de la machine choisie.
- `min_start_time` : le temps minimum pour commencer = la fin du dernier prédécesseur.

### `machine.py` — La classe Machine

Une machine c'est :
- Ses paramètres fixes : `set_up_time`, `set_up_energy`, `tear_down_time`, `tear_down_energy`, `min_consumption` (conso au repos), `end_time` (deadline).
- Sa liste d'opérations planifiées.
- Ses `start_times` et `stop_times` (quand elle s'allume/s'éteint).

**Points importants :**
- `add_operation(operation, start_time)` : si la machine est éteinte, on l'allume d'abord. Le start réel de l'opération = `max(start_time, machine_start + set_up_time, fin dernière opération)`.
- `working_time` : durée totale entre le premier allumage et `end_time`.
- `stop_times` : si la machine n'a pas été explicitement arrêtée, on considère qu'elle s'arrête à `end_time`.
- `total_energy_consumption` : somme de l'énergie de set_up + tear_down + opérations + idle (repos). L'énergie au repos = `min_consumption (kW) × temps_idle (min) / 60` pour convertir en kWh.

### `job.py` — La classe Job

Un job c'est :
- Une liste ordonnée d'opérations.
- Un curseur `_next_op_index` qui pointe vers la prochaine opération à planifier.

**Points importants :**
- `add_operation` : ajoute une opération ET crée automatiquement les liens de précédence (prédécesseur/successeur) avec l'opération précédente du job.
- `schedule_operation` : avance le curseur (on a planifié une opération, on passe à la suivante).
- `planned` : vrai si toutes les opérations ont été planifiées.
- `completion_time` : le `end_time` de la dernière opération assignée.

### `instance.py` — La classe Instance

Lit les fichiers CSV et crée tous les objets :
- `from_file(folderpath)` : lit `jspX_op.csv` et `jspX_mach.csv`.
- Pour le fichier op : chaque ligne = une combinaison (job, opération, machine, durée, énergie). On crée le Job et l'Operation s'ils n'existent pas encore, et on ajoute la machine comme option.
- Pour le fichier mach : chaque ligne = les paramètres d'une machine.

---

## Classe Solution {#classe-solution}

C'est le planning complet. Elle utilise l'Instance comme support (toutes les données sont là) :

- `available_operations` : retourne la première opération non planifiée de chaque job. C'est comme ça qu'on sait quoi planifier ensuite.
- `schedule(operation, machine)` : planifie une opération sur une machine. Calcule automatiquement le bon moment de départ.
- `is_feasible` : vérifie toutes les contraintes (précédence, non-chevauchement, deadline machine).
- `objective` : la fonction objectif pondérée `0.5 × énergie + 0.3 × Cmax + 0.2 × ΣCi`.
- `evaluate` : si réalisable → `objective`. Si non réalisable → `objective + 10^6 × nb_violations`.
- `gantt(colormap)` : génère un joli diagramme de Gantt.

**Attention :** la Solution ne copie pas l'Instance, elle la modifie directement. C'est pour ça que `reset()` est important avant de construire une nouvelle solution.

---

## Heuristiques constructives {#heuristiques}

### Greedy (glouton)

```python
while il reste des opérations disponibles:
    pour chaque opération disponible:
        pour chaque machine compatible:
            calculer l'énergie
    choisir la paire (opération, machine) avec l'énergie la plus basse
    planifier cette opération sur cette machine
```

C'est **glouton** parce qu'à chaque étape on fait le choix localement optimal (énergie minimale) sans jamais revenir en arrière.

**Avantage :** rapide, déterministe (même résultat à chaque fois).
**Inconvénient :** peut donner une solution médiocre globalement car on ne regarde pas les conséquences à long terme.

### NonDeterminist (aléatoire)

```python
while il reste des opérations disponibles:
    choisir une opération au hasard
    choisir une machine compatible au hasard
    planifier
```

**Avantage :** donne une solution différente à chaque exécution, donc on peut en lancer plusieurs et garder la meilleure.
**Inconvénient :** qualité variable.

---

## Voisinages {#voisinages}

Un **voisinage** c'est l'ensemble des solutions qu'on peut obtenir en faisant UN petit changement à la solution actuelle.

### SwapMachineNeighborhood

Pour chaque opération, on essaie de la mettre sur une autre machine compatible.

**Exemple :** si l'opération O1 est sur M2, on essaie M0, M1, M3.

- **Taille :** N × (M-1) au max → polynomiale.
- **On peut tout atteindre :** non, ce voisinage ne modifie que l'affectation machine sans changer l'ordre des opérations sur chaque machine.

### SwapOrderNeighborhood

Pour chaque machine, on essaie d'échanger l'ordre de deux opérations consécutives.

**Exemple :** sur M1, si on a O1 puis O3, on essaie O3 puis O1.

- **Taille :** nombre d'opérations total - nb_machines → polynomiale.
- **On peut tout atteindre :** non, car on ne change que l'ordre local.

### Comment ça marche techniquement

Le truc subtil c'est que l'Instance est **mutable** (modifiable). Quand on teste un voisin, on :
1. Sauvegarde les assignations actuelles `[(op_id, machine_id), ...]`.
2. Modifie une assignation.
3. `reset()` l'instance et reconstruit toute la solution avec `_rebuild_solution`.
4. Évalue.
5. Si c'est mieux, on garde. Sinon, on remet l'ancien état.

---

## Recherche locale {#recherche-locale}

### FirstNeighborLocalSearch

```
solution = NonDeterminist()
tant que pas fini:
    voisin = premier voisin améliorant (SwapMachine)
    si voisin est meilleur:
        solution = voisin
    sinon:
        STOP
```

C'est rapide car on s'arrête au premier voisin qui améliore.

### BestNeighborLocalSearch

```
solution = NonDeterminist()
tant que pas fini:
    meilleur1 = meilleur voisin de SwapMachine
    meilleur2 = meilleur voisin de SwapOrder
    prendre le meilleur des deux
    si amélioration:
        solution = meilleur
    sinon:
        STOP
```

C'est plus lent (on explore TOUT le voisinage) mais plus précis.

**Subtilité technique :** entre les deux appels de voisinage, il faut **restaurer** l'état de la solution car chaque voisinage modifie l'instance.

---

## Tests {#tests}

### test_machine.py
- `testWorkingTime` : vérifie que le working time = end_time - premier allumage.
- `testTotalEnergyConsumption` : vérifie le calcul de l'énergie totale (set_up + tear_down + opérations + idle).

### test_job.py
- `testCompletionTime` : vérifie que le completion time = fin de la dernière opération planifiée.

### test_instance.py
- `test_from_file` : vérifie que la lecture du CSV produit le bon nombre de machines, jobs, opérations.

### test_solution.py
- `test_init_sol` : vérifie qu'au début, toutes les opérations sont là et qu'il y a une opération disponible par job.
- `test_schedule_op` : planifie 4 opérations et vérifie chaque détail (machine, durée, énergie, start/end time, working time, start_times/stop_times). C'est le test le plus complet.

---

## Script de comparaison {#comparaison}

Le fichier `src/scheduling/compare.py` :
1. Charge les instances `jsp2` à `jsp5`.
2. Pour chaque instance, lance les 4 algorithmes.
3. Les algos non-déterministes sont lancés 5 fois, on garde la meilleure solution.
4. Affiche un tableau avec : objectif, Cmax, ΣCi, énergie, faisabilité, temps.

Pour le lancer :
```bash
cd /home/yacineos/dev/university/TP
source .venv/bin/activate
python -m src.scheduling.compare
```

---

## Comment lancer le code {#lancer-le-code}

### Prérequis
```bash
cd /home/yacineos/dev/university/TP
source .venv/bin/activate
pip install pytest matplotlib
```

### Lancer les tests
```bash
python -m pytest src/scheduling/tests/ -v
```

### Lancer le script de comparaison
```bash
python -m src.scheduling.compare
```

### Générer un diagramme de Gantt
```python
from src.scheduling.instance.instance import Instance
from src.scheduling.optim.constructive import Greedy

inst = Instance.from_file("data/jsp2")
sol = Greedy().run(inst)
plt = sol.gantt("tab20")
plt.savefig("gantt_jsp2.png")
```

---

## Résumé des choix importants

| Choix | Pourquoi |
|-------|----------|
| Poids objectif : énergie 0.5, Cmax 0.3, ΣCi 0.2 | L'énoncé dit que l'énergie est prioritaire |
| Pénalité 10^6 pour non-faisabilité | Suffisamment forte pour dissuader, mais permet de comparer deux solutions non réalisables |
| Greedy sur l'énergie | C'est l'objectif principal |
| SwapMachine comme voisinage principal | Peut atteindre toutes les solutions, bon pouvoir d'exploration |
| max_iter limité | Évite les temps de calcul trop longs sur les grosses instances |


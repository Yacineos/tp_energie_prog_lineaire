"""Heuristiques constructives pour le problème de scheduling.

Ce module contient des algorithmes constructifs qui construisent une solution
complète en assignant les opérations une par une aux machines.
"""
from typing import Dict
import random

from src.scheduling.instance.instance import Instance
from src.scheduling.solution import Solution
from src.scheduling.optim.heuristics import Heuristic


class Greedy(Heuristic):
    # Algorithme glouton : à chaque itération, on choisit la paire (opération, machine)
    # qui minimise la consommation énergétique. C'est un algorithme constructif glouton
    # car chaque choix est définitif et localement optimal.
    # Complexité : O(N² × M) avec N = nombre d'opérations, M = nombre de machines.

    def __init__(self, params: Dict=dict()):
        super().__init__(params)

    def run(self, instance: Instance, params: Dict=dict()) -> Solution:
        sol = Solution(instance)
        sol.reset()

        while sol.available_operations:
            best_op = None
            best_machine = None
            best_energy = float('inf')

            for op in sol.available_operations:
                for mid, (pt, ec) in op.machine_options.items():
                    if ec < best_energy:
                        best_energy = ec
                        best_op = op
                        best_machine = instance.get_machine(mid)

            if best_op is None:
                break
            sol.schedule(best_op, best_machine)

        return sol


class NonDeterminist(Heuristic):
    # Algorithme non-déterministe (aléatoire) : à chaque itération, on choisit
    # une opération disponible au hasard et on l'affecte à une machine compatible
    # tirée aléatoirement. Utile pour générer des solutions initiales diversifiées
    # dans le cadre d'une recherche locale multi-start.
    # Complexité : O(N) avec N = nombre d'opérations.

    def __init__(self, params: Dict=dict()):
        super().__init__(params)
        self._seed = params.get('seed', None)

    def run(self, instance: Instance, params: Dict=dict()) -> Solution:
        seed = params.get('seed', self._seed)
        if seed is not None:
            random.seed(seed)

        sol = Solution(instance)
        sol.reset()

        while sol.available_operations:
            op = random.choice(sol.available_operations)
            machine_ids = list(op.machine_options.keys())
            mid = random.choice(machine_ids)
            machine = instance.get_machine(mid)
            sol.schedule(op, machine)

        return sol


if __name__ == "__main__":
    from src.scheduling.tests.test_utils import TEST_FOLDER_DATA
    import os
    inst = Instance.from_file(TEST_FOLDER_DATA + os.path.sep + "jsp1")
    heur = NonDeterminist()
    sol = heur.run(inst)
    plt = sol.gantt("tab20")
    plt.savefig("gantt.png")

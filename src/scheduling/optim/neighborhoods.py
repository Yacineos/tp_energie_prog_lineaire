"""Structures de voisinage pour la recherche locale.

Ce module définit les voisinages utilisés par les algorithmes de recherche locale :
- SwapMachineNeighborhood : change l'affectation machine d'une opération
- SwapOrderNeighborhood : échange l'ordre de deux opérations consécutives sur une machine
"""
from typing import Dict

from src.scheduling.instance.instance import Instance
from src.scheduling.solution import Solution


class Neighborhood(object):

    def __init__(self, instance: Instance, params: Dict=dict()):
        self._instance = instance

    def best_neighbor(self, sol: Solution) -> Solution:
        raise NotImplementedError

    def first_better_neighbor(self, sol: Solution):
        raise NotImplementedError


# Fonction utilitaire : reconstruit une solution complète à partir d'une liste
# d'affectations (op_id, machine_id). Nécessaire car les voisinages modifient
# l'état interne de l'instance, il faut donc la réinitialiser et rejouer.
def _rebuild_solution(instance: Instance, assignments: list) -> Solution:
    sol = Solution(instance)
    sol.reset()
    for op_id, mid in assignments:
        op = instance.get_operation(op_id)
        machine = instance.get_machine(mid)
        if op in sol.available_operations:
            sol.schedule(op, machine)
    return sol


# Fonction utilitaire : extrait les affectations courantes (op_id, machine_id)
# triées par temps de début pour pouvoir les rejouer dans le bon ordre.
def _extract_assignments(instance: Instance) -> list:
    assigned = []
    for op in instance.operations:
        if op.assigned:
            assigned.append((op.operation_id, op.assigned_to, op.start_time))
    assigned.sort(key=lambda x: x[2])
    return [(a[0], a[1]) for a in assigned]


class SwapMachineNeighborhood(Neighborhood):
    # Voisinage par changement de machine :
    # Pour chaque opération, on teste toutes les machines alternatives compatibles.
    # Taille du voisinage : O(N × M) avec N = nb opérations, M = nb machines.
    # Ce voisinage ne modifie PAS l'ordre des opérations sur les machines.

    def __init__(self, instance: Instance, params: Dict=dict()):
        super().__init__(instance, params)

    def best_neighbor(self, sol: Solution) -> Solution:
        current_eval = sol.evaluate
        initial_assignments = _extract_assignments(self._instance)
        best_eval = current_eval
        best_assignments = None  # on garde les DONNEES, pas l'objet Solution
    
        for i, (op_id, mid) in enumerate(initial_assignments):
            op = self._instance.get_operation(op_id)
            for alt_mid in op.machine_options:
                if alt_mid == mid:
                    continue
                new_assignments = initial_assignments.copy()
                new_assignments[i] = (op_id, alt_mid)
                candidate = _rebuild_solution(self._instance, new_assignments)
                cand_eval = candidate.evaluate
                if cand_eval < best_eval:
                    best_eval = cand_eval
                    best_assignments = new_assignments  # sauvegarde des donnees
    
        # Reconstruction finale a partir des donnees
        if best_assignments is not None:
            return _rebuild_solution(self._instance, best_assignments)
        # Aucune amelioration : on restaure l'etat initial
        return _rebuild_solution(self._instance, initial_assignments)


    def first_better_neighbor(self, sol: Solution) -> Solution:
        current_eval = sol.evaluate
        assignments = _extract_assignments(self._instance)

        for i, (op_id, mid) in enumerate(assignments):
            op = self._instance.get_operation(op_id)
            for alt_mid in op.machine_options:
                if alt_mid == mid:
                    continue
                new_assignments = assignments.copy()
                new_assignments[i] = (op_id, alt_mid)
                candidate = _rebuild_solution(self._instance, new_assignments)
                if candidate.evaluate < current_eval:
                    return candidate
                else:
                    candidate.reset()

        _rebuild_solution(self._instance, assignments)
        return sol


class SwapOrderNeighborhood(Neighborhood):
    # Voisinage par échange d'ordre :
    # Pour chaque machine, on échange l'ordre de deux opérations consécutives.
    # Taille du voisinage : O(N - M) avec N = nb opérations, M = nb machines.
    # Ce voisinage ne modifie PAS l'affectation des opérations aux machines.

    def __init__(self, instance: Instance, params: Dict=dict()):
        super().__init__(instance, params)

    def best_neighbor(self, sol: Solution) -> Solution:
        current_eval = sol.evaluate
        initial_assignments = _extract_assignments(self._instance)
        best_eval = current_eval
        best_assignments = None
    
        machine_ops = {}
        for idx, (op_id, mid) in enumerate(initial_assignments):
            machine_ops.setdefault(mid, []).append((idx, op_id))
    
        for mid, ops_list in machine_ops.items():
            for j in range(len(ops_list) - 1):
                idx1, op_id1 = ops_list[j]
                idx2, op_id2 = ops_list[j + 1]
                new_assignments = initial_assignments.copy()
                new_assignments[idx1] = (op_id2, mid)
                new_assignments[idx2] = (op_id1, mid)
                candidate = _rebuild_solution(self._instance, new_assignments)
                cand_eval = candidate.evaluate
                if cand_eval < best_eval:
                    best_eval = cand_eval
                    best_assignments = new_assignments
    
        if best_assignments is not None:
            return _rebuild_solution(self._instance, best_assignments)
        return _rebuild_solution(self._instance, initial_assignments)


    def first_better_neighbor(self, sol: Solution) -> Solution:
        current_eval = sol.evaluate
        assignments = _extract_assignments(self._instance)

        machine_ops = {}
        for idx, (op_id, mid) in enumerate(assignments):
            machine_ops.setdefault(mid, []).append((idx, op_id))

        for mid, ops_list in machine_ops.items():
            for j in range(len(ops_list) - 1):
                idx1, op_id1 = ops_list[j]
                idx2, op_id2 = ops_list[j + 1]
                new_assignments = assignments.copy()
                new_assignments[idx1] = (op_id2, mid)
                new_assignments[idx2] = (op_id1, mid)
                candidate = _rebuild_solution(self._instance, new_assignments)
                if candidate.evaluate < current_eval:
                    return candidate
                else:
                    candidate.reset()

        _rebuild_solution(self._instance, assignments)
        return sol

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


def _rebuild_solution(instance: Instance, assignments: list) -> Solution:
    sol = Solution(instance)
    sol.reset()
    for op_id, mid in assignments:
        op = instance.get_operation(op_id)
        machine = instance.get_machine(mid)
        if op in sol.available_operations:
            sol.schedule(op, machine)
    return sol


def _extract_assignments(instance: Instance) -> list:
    assigned = []
    for op in instance.operations:
        if op.assigned:
            assigned.append((op.operation_id, op.assigned_to, op.start_time))
    assigned.sort(key=lambda x: x[2])
    return [(a[0], a[1]) for a in assigned]


class SwapMachineNeighborhood(Neighborhood):

    def __init__(self, instance: Instance, params: Dict=dict()):
        super().__init__(instance, params)

    def best_neighbor(self, sol: Solution) -> Solution:
        current_eval = sol.evaluate
        best_sol = sol
        best_eval = current_eval
        assignments = _extract_assignments(self._instance)

        for i, (op_id, mid) in enumerate(assignments):
            op = self._instance.get_operation(op_id)
            for alt_mid in op.machine_options:
                if alt_mid == mid:
                    continue
                new_assignments = assignments.copy()
                new_assignments[i] = (op_id, alt_mid)
                candidate = _rebuild_solution(self._instance, new_assignments)
                cand_eval = candidate.evaluate
                if cand_eval < best_eval:
                    best_eval = cand_eval
                    best_sol = candidate
                else:
                    candidate.reset()

        if best_sol is not sol:
            return best_sol
        _rebuild_solution(self._instance, assignments)
        return sol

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

    def __init__(self, instance: Instance, params: Dict=dict()):
        super().__init__(instance, params)

    def best_neighbor(self, sol: Solution) -> Solution:
        current_eval = sol.evaluate
        best_sol = sol
        best_eval = current_eval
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
                cand_eval = candidate.evaluate
                if cand_eval < best_eval:
                    best_eval = cand_eval
                    best_sol = candidate
                else:
                    candidate.reset()

        if best_sol is not sol:
            return best_sol
        _rebuild_solution(self._instance, assignments)
        return sol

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

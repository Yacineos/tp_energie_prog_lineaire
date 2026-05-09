from typing import Dict

from src.scheduling.optim.heuristics import Heuristic
from src.scheduling.instance.instance import Instance
from src.scheduling.solution import Solution
from src.scheduling.optim.constructive import NonDeterminist
from src.scheduling.optim.neighborhoods import SwapMachineNeighborhood, SwapOrderNeighborhood, _extract_assignments, _rebuild_solution


class FirstNeighborLocalSearch(Heuristic):

    def __init__(self, params: Dict=dict()):
        super().__init__(params)
        self._max_iter = params.get('max_iter', 100)

    def run(self, instance: Instance, InitClass=NonDeterminist,
            NeighborClass=SwapMachineNeighborhood, params: Dict=dict()) -> Solution:
        init_heur = InitClass(params)
        sol = init_heur.run(instance, params)
        neighborhood = NeighborClass(instance, params)

        for _ in range(self._max_iter):
            new_sol = neighborhood.first_better_neighbor(sol)
            if new_sol is sol or new_sol.evaluate >= sol.evaluate:
                break
            sol = new_sol

        return sol


class BestNeighborLocalSearch(Heuristic):

    def __init__(self, params: Dict=dict()):
        super().__init__(params)
        self._max_iter = params.get('max_iter', 50)

    def run(self, instance: Instance, InitClass=NonDeterminist,
            NeighborClass=None, params: Dict=dict()) -> Solution:
        init_heur = InitClass(params)
        sol = init_heur.run(instance, params)
        neigh1 = SwapMachineNeighborhood(instance, params)
        neigh2 = SwapOrderNeighborhood(instance, params)

        for _ in range(self._max_iter):
            current_assignments = _extract_assignments(instance)
            current_eval = sol.evaluate

            best1 = neigh1.best_neighbor(sol)
            eval1 = best1.evaluate
            assign1 = _extract_assignments(instance)

            sol = _rebuild_solution(instance, current_assignments)

            best2 = neigh2.best_neighbor(sol)
            eval2 = best2.evaluate
            assign2 = _extract_assignments(instance)

            if eval1 < eval2 and eval1 < current_eval:
                sol = _rebuild_solution(instance, assign1)
            elif eval2 < current_eval:
                sol = _rebuild_solution(instance, assign2)
            else:
                sol = _rebuild_solution(instance, current_assignments)
                break

        return sol


if __name__ == "__main__":
    from src.scheduling.tests.test_utils import TEST_FOLDER_DATA
    import os
    inst = Instance.from_file(TEST_FOLDER_DATA + os.path.sep + "jsp1")
    heur = FirstNeighborLocalSearch()
    sol = heur.run(inst, NonDeterminist, SwapMachineNeighborhood)
    plt = sol.gantt("tab20")
    plt.savefig("gantt.png")

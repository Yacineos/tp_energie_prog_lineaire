import os
import time

from src.scheduling.instance.instance import Instance
from src.scheduling.optim.constructive import Greedy, NonDeterminist
from src.scheduling.optim.local_search import FirstNeighborLocalSearch, BestNeighborLocalSearch
from src.scheduling.optim.neighborhoods import SwapMachineNeighborhood

NB_RUNS = 5
DATA_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'data')
INSTANCES = ['jsp2', 'jsp3', 'jsp4', 'jsp5']


def run_greedy(instance):
    start = time.time()
    heur = Greedy()
    sol = heur.run(instance)
    elapsed = time.time() - start
    return sol, elapsed


def run_non_determinist(instance, nb_runs=NB_RUNS):
    best_sol = None
    best_eval = float('inf')
    start = time.time()
    for i in range(nb_runs):
        heur = NonDeterminist({'seed': i})
        sol = heur.run(instance)
        ev = sol.evaluate
        if ev < best_eval:
            best_eval = ev
            best_sol = sol
    elapsed = time.time() - start
    return best_sol, elapsed


def run_first_neighbor_ls(instance, nb_runs=NB_RUNS):
    best_sol = None
    best_eval = float('inf')
    start = time.time()
    for i in range(nb_runs):
        heur = FirstNeighborLocalSearch({'max_iter': 20})
        sol = heur.run(instance, NonDeterminist, SwapMachineNeighborhood, {'seed': i})
        ev = sol.evaluate
        if ev < best_eval:
            best_eval = ev
            best_sol = sol
    elapsed = time.time() - start
    return best_sol, elapsed


def run_best_neighbor_ls(instance, nb_runs=NB_RUNS):
    best_sol = None
    best_eval = float('inf')
    start = time.time()
    for i in range(nb_runs):
        heur = BestNeighborLocalSearch({'max_iter': 10})
        sol = heur.run(instance, NonDeterminist, None, {'seed': i})
        ev = sol.evaluate
        if ev < best_eval:
            best_eval = ev
            best_sol = sol
    elapsed = time.time() - start
    return best_sol, elapsed


def main():
    print(f"{'Instance':<12} {'Algo':<25} {'Objective':>10} {'Cmax':>6} {'SumCi':>8} {'Energy':>10} {'Feasible':>8} {'Time(s)':>8}")
    print("-" * 95)

    for inst_name in INSTANCES:
        inst_path = os.path.join(DATA_FOLDER, inst_name)
        if not os.path.exists(inst_path):
            print(f"  {inst_name}: folder not found, skipping.")
            continue

        algorithms = [
            ("Greedy", run_greedy),
            ("NonDeterminist", run_non_determinist),
            ("FirstNeighborLS", run_first_neighbor_ls),
            ("BestNeighborLS", run_best_neighbor_ls),
        ]

        for algo_name, algo_func in algorithms:
            inst = Instance.from_file(inst_path)
            try:
                sol, elapsed = algo_func(inst)
                print(f"{inst_name:<12} {algo_name:<25} {sol.objective:>10.2f} {sol.cmax:>6} {sol.sum_ci:>8} "
                      f"{sol.total_energy_consumption:>10.2f} {str(sol.is_feasible):>8} {elapsed:>8.3f}")
            except Exception as e:
                print(f"{inst_name:<12} {algo_name:<25} ERROR: {e}")

        print()


if __name__ == "__main__":
    main()

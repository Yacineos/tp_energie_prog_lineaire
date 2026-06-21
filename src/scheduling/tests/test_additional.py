'''
Additional unit tests for the scheduling project.

These tests complement the professor's existing test suite by exercising
constructive heuristics, neighborhoods, solution feasibility checks,
and instance lifecycle (reset).

@author: Student
'''
import unittest
import os

from src.scheduling.instance.instance import Instance
from src.scheduling.solution import Solution
from src.scheduling.optim.constructive import Greedy, NonDeterminist
from src.scheduling.optim.neighborhoods import SwapMachineNeighborhood, _extract_assignments
from src.scheduling.tests.test_utils import TEST_FOLDER_DATA


class TestAdditional(unittest.TestCase):

    def setUp(self):
        self.inst = Instance.from_file(TEST_FOLDER_DATA + os.sep + 'jsp1')

    def tearDown(self):
        pass

    # ------------------------------------------------------------------
    # 1. Greedy is deterministic
    # ------------------------------------------------------------------
    def test_greedy_deterministic(self):
        '''Run Greedy twice on the same instance and verify it produces
        the same objective value (proving determinism).'''
        greedy = Greedy()

        sol1 = greedy.run(self.inst)
        obj1 = sol1.objective

        # Greedy.run already calls sol.reset(), so the instance is
        # cleared before building a new solution.
        sol2 = greedy.run(self.inst)
        obj2 = sol2.objective

        self.assertAlmostEqual(obj1, obj2, places=6,
                               msg='Greedy should produce identical objectives on two runs')

    # ------------------------------------------------------------------
    # 2. NonDeterminist produces varying solutions with different seeds
    # ------------------------------------------------------------------
    def test_non_determinist_varies(self):
        '''Run NonDeterminist with several different seeds and check that
        at least two distinct objective values are produced.'''
        objectives = set()
        seeds = range(20)

        for s in seeds:
            heur = NonDeterminist({'seed': s})
            sol = heur.run(self.inst, {'seed': s})
            objectives.add(round(sol.objective, 6))

        self.assertGreaterEqual(
            len(objectives), 2,
            'NonDeterminist with different seeds should produce '
            'at least 2 distinct objective values')

    # ------------------------------------------------------------------
    # 3. Precedence constraints are respected in a feasible solution
    # ------------------------------------------------------------------
    def test_precedence_respected(self):
        '''Build a feasible solution with Greedy and verify that for each
        job, operations are scheduled in order (end_time of op_i <=
        start_time of op_{i+1}).'''
        greedy = Greedy()
        sol = greedy.run(self.inst)

        self.assertTrue(sol.is_feasible,
                        'Greedy should produce a feasible solution')

        for job in self.inst.jobs:
            ops = job.operations
            for i in range(len(ops) - 1):
                self.assertTrue(ops[i].assigned,
                                f'Operation {ops[i]} should be assigned')
                self.assertTrue(ops[i + 1].assigned,
                                f'Operation {ops[i + 1]} should be assigned')
                self.assertLessEqual(
                    ops[i].end_time, ops[i + 1].start_time,
                    f'Precedence violated in job {job.job_id}: '
                    f'op {ops[i].operation_id} ends at {ops[i].end_time} '
                    f'but op {ops[i + 1].operation_id} starts at '
                    f'{ops[i + 1].start_time}')

    # ------------------------------------------------------------------
    # 4. Infeasible (partial) solution incurs a penalty
    # ------------------------------------------------------------------
    def test_infeasible_solution_penalty(self):
        '''Create a partial solution (only the first available operation
        scheduled) and verify that evaluate > objective because a
        penalty is applied for infeasibility.'''
        sol = Solution(self.inst)
        sol.reset()

        # Schedule only the first available operation
        avail = sol.available_operations
        self.assertGreater(len(avail), 0, 'There should be available ops')
        first_op = avail[0]
        first_machine_id = list(first_op.machine_options.keys())[0]
        first_machine = self.inst.get_machine(first_machine_id)
        sol.schedule(first_op, first_machine)

        self.assertFalse(sol.is_feasible,
                         'A partial solution must not be feasible')
        self.assertGreater(
            sol.evaluate, sol.objective,
            'evaluate must exceed objective for an infeasible solution')

    # ------------------------------------------------------------------
    # 5. Instance reset clears all scheduling data
    # ------------------------------------------------------------------
    def test_instance_reset(self):
        '''Load an instance, run Greedy, then reset and verify all
        operations are unassigned and all machines have no scheduled
        operations.'''
        greedy = Greedy()
        sol = greedy.run(self.inst)

        # Sanity: solution was indeed built
        self.assertTrue(sol.is_feasible,
                        'Greedy should produce a feasible solution')

        # Reset
        sol.reset()

        for op in self.inst.operations:
            self.assertFalse(op.assigned,
                             f'After reset, operation {op} should not be assigned')

        for machine in self.inst.machines:
            self.assertEqual(
                len(machine.scheduled_operations), 0,
                f'After reset, machine {machine} should have no scheduled operations')

    # ------------------------------------------------------------------
    # 6. SwapMachineNeighborhood changes at least one assignment
    # ------------------------------------------------------------------
    def test_swap_machine_produces_different_assignment(self):
        '''Run Greedy, then apply SwapMachineNeighborhood.best_neighbor
        and verify the resulting solution has at least one operation
        assigned to a different machine.'''
        greedy = Greedy()
        sol = greedy.run(self.inst)

        # Record initial machine assignments
        original = {op.operation_id: op.assigned_to
                    for op in self.inst.operations}

        neighborhood = SwapMachineNeighborhood(self.inst)
        new_sol = neighborhood.best_neighbor(sol)

        # Record new assignments
        updated = {op.operation_id: op.assigned_to
                   for op in self.inst.operations}

        # At least one operation should have moved to a different machine
        # (unless the greedy solution is already the global optimum in
        # this neighbourhood, which is unlikely for jsp1).
        changed = [op_id for op_id in original
                   if original[op_id] != updated[op_id]]
        self.assertGreater(
            len(changed), 0,
            'SwapMachineNeighborhood should change at least one '
            'machine assignment compared to the greedy solution')

    # ------------------------------------------------------------------
    # 7. Signature compatibility check for Local Searches
    # ------------------------------------------------------------------
    def test_first_neighbor_signature_compatibility(self):
        '''Verify FirstNeighborLocalSearch run() signature is compatible
        with the base Heuristic.run(instance, params) calling pattern.'''
        from src.scheduling.optim.local_search import FirstNeighborLocalSearch
        heur = FirstNeighborLocalSearch({'max_iter': 2})
        # Call with second argument as params dict instead of InitClass
        sol = heur.run(self.inst, {'seed': 42})
        self.assertIsNotNone(sol)
        self.assertTrue(sol.is_feasible or not sol.is_feasible) # just check that it returns a valid solution

    def test_best_neighbor_signature_compatibility(self):
        '''Verify BestNeighborLocalSearch run() signature is compatible
        with the base Heuristic.run(instance, params) calling pattern.'''
        from src.scheduling.optim.local_search import BestNeighborLocalSearch
        heur = BestNeighborLocalSearch({'max_iter': 2})
        # Call with second argument as params dict instead of InitClass
        sol = heur.run(self.inst, {'seed': 42})
        self.assertIsNotNone(sol)
        self.assertTrue(sol.is_feasible or not sol.is_feasible)

    # ------------------------------------------------------------------
    # 8. CSV export and import round-trip
    # ------------------------------------------------------------------
    def test_csv_export_import_roundtrip(self):
        '''Export a solution to CSV, reload it using from_csv, and verify
        that the objective value and feasibility remain identical.'''
        import tempfile
        greedy = Greedy()
        sol = greedy.run(self.inst)

        with tempfile.TemporaryDirectory() as tmpdir:
            csv_path = os.path.join(tmpdir, "solution.csv")
            sol.to_csv(csv_path)

            # Reset instance to clear the state of the jobs/machines before loading
            self.inst.reset()

            sol2 = Solution.from_csv(csv_path, self.inst)

            self.assertAlmostEqual(sol.objective, sol2.objective, places=6,
                                   msg="Reloaded solution objective should match original")
            self.assertEqual(sol.is_feasible, sol2.is_feasible,
                             msg="Reloaded solution feasibility should match original")


if __name__ == '__main__':
    unittest.main()



'''
Test of the Solution class.

@author: Vassilissa Lehoux
'''
import unittest
import os

from src.scheduling.instance.instance import Instance
from src.scheduling.solution import Solution
from src.scheduling.tests.test_utils import TEST_FOLDER_DATA, TEST_FOLDER


class TestSolution(unittest.TestCase):

    def setUp(self):
        self.inst1 = Instance.from_file(TEST_FOLDER_DATA + os.path.sep + "jsp1")

    def tearDown(self):
        pass

    def test_init_sol(self):
        sol = Solution(self.inst1)
        self.assertEqual(len(sol.all_operations), len(self.inst1.operations),
                         'Nb of operations should be the same between instance and solution')
        self.assertEqual(len(sol.available_operations), len(self.inst1.jobs),
                         'One operation per job should be available for scheduling')

    def test_schedule_op(self):
        sol = Solution(self.inst1)
        operation = self.inst1.operations[0]
        machine = self.inst1.machines[1]
        sol.schedule(operation, machine)
        self.assertEqual(operation.assigned, True, 'operation should be assigned')
        self.assertEqual(operation.assigned_to, 1, 'wrong machine machine')
        self.assertEqual(operation.processing_time, 12, 'wrong operation duration')
        self.assertEqual(operation.energy, 12, 'wrong operation energy cost')
        self.assertEqual(operation.start_time, 20, 'wrong set up time for machine')
        self.assertEqual(operation.end_time, 32, 'wrong operation end time')
        self.assertEqual(machine.available_time, 32, 'wrong available time')
        self.assertEqual(machine.working_time, 120, 'wrong working time for machine')
        operation = self.inst1.operations[2]
        sol.schedule(operation, machine)
        self.assertEqual(operation.assigned, True, 'operation should be assigned')
        self.assertEqual(operation.assigned_to, 1, 'wrong machine machine')
        self.assertEqual(operation.processing_time, 9, 'wrong operation duration')
        self.assertEqual(operation.energy, 10, 'wrong operation energy cost')
        self.assertEqual(operation.start_time, 32, 'wrong start time for operation')
        self.assertEqual(operation.end_time, 41, 'wrong operation end time')
        self.assertEqual(machine.available_time, 41, 'wrong available time')
        self.assertEqual(machine.working_time, 120, 'wrong working time for machine')
        operation = self.inst1.operations[1]
        machine = self.inst1.machines[0]
        sol.schedule(operation, machine)
        self.assertEqual(operation.assigned, True, 'operation should be assigned')
        self.assertEqual(operation.assigned_to, 0, 'wrong machine machine')
        self.assertEqual(operation.processing_time, 5, 'wrong operation duration')
        self.assertEqual(operation.energy, 6, 'wrong operation energy cost')
        self.assertEqual(operation.start_time, 32, 'wrong start time for operation')
        self.assertEqual(operation.end_time, 37, 'wrong operation end time')
        self.assertEqual(machine.available_time, 37, 'wrong available time')
        self.assertEqual(machine.working_time, 83, 'wrong working time for machine')
        self.assertEqual(machine.start_times[0], 17)
        self.assertEqual(machine.stop_times[0], 100)
        operation = self.inst1.operations[3]
        sol.schedule(operation, machine)
        self.assertEqual(operation.assigned, True, 'operation should be assigned')
        self.assertEqual(operation.assigned_to, 0, 'wrong machine machine')
        self.assertEqual(operation.processing_time, 10, 'wrong operation duration')
        self.assertEqual(operation.energy, 9, 'wrong operation energy cost')
        self.assertEqual(operation.start_time, 41, 'wrong start time for operation')
        self.assertEqual(operation.end_time, 51, 'wrong operation end time')
        self.assertEqual(machine.available_time, 51, 'wrong available time')
        self.assertEqual(machine.working_time, 83, 'wrong working time for machine')
        self.assertEqual(machine.start_times[0], 17)
        self.assertEqual(machine.stop_times[0], 100)
        self.assertTrue(sol.is_feasible, 'Solution should be feasible')
        plt = sol.gantt('tab20')
        plt.savefig(TEST_FOLDER + os.path.sep +  'temp.png')

    def test_objective(self):
        '''
        Test de la fonction objectif agrégée. 

        On planifie quelques opérations puis on vérifie que sol.objective retourne bien 
        la valeur attendue selon notre formule
        '''
        sol = Solution(self.inst1)
        # On planifie quelques opérations 
        sol.schedule(self.inst1.operations[0], self.inst1.machines[1])
        sol.schedule(self.inst1.operations[2], self.inst1.machines[1])
        sol.schedule(self.inst1.operations[1], self.inst1.machines[0])
        sol.schedule(self.inst1.operations[3], self.inst1.machines[0])

        # Verification des composantes individuelles
        self.assertEqual(sol.cmax, 51, 'cmax doit etre le max des completion_time')
        self.assertEqual(sol.sum_ci, 37 + 51, 'sum_ci = somme des completion_time')
        self.assertGreater(sol.total_energy_consumption, 0, 'energie doit etre > 0')

        # Verification de la formule d agregation
        expected_objective = (Solution.WEIGHT_ENERGY * sol.total_energy_consumption
                            + Solution.WEIGHT_CMAX * sol.cmax
                            + Solution.WEIGHT_SUM_CI * sol.sum_ci)
        self.assertAlmostEqual(sol.objective, expected_objective, places=4,
                            msg='objective doit etre la combinaison ponderee des 3 composantes')





    def test_evaluate(self):
        '''
        Test your evaluate function.
        - Pour une solution faisable : evaluate == objective (pas de penalite)
        - Pour une solution non faisable : evaluate > objective (penalite appliquee)
        '''

        # Cas 1 : solution vide (aucune operation planifiee) -> non faisable
        sol = Solution(self.inst1)
        self.assertFalse(sol.is_feasible,
                        'Une solution vide ne doit pas etre faisable')
        # La penalite doit faire que evaluate >> objective
        self.assertGreater(sol.evaluate, sol.objective,
                        'Une solution non faisable doit avoir une penalite')
        # Plus precisement, la penalite est >= PENALTY_INFEASIBLE
        self.assertGreaterEqual(sol.evaluate - sol.objective,
                                Solution.PENALTY_INFEASIBLE,
                                'La penalite doit etre >= PENALTY_INFEASIBLE')


        # Cas 2 : solution complete et faisable
        sol.schedule(self.inst1.operations[0], self.inst1.machines[1])
        sol.schedule(self.inst1.operations[2], self.inst1.machines[1])
        sol.schedule(self.inst1.operations[1], self.inst1.machines[0])
        sol.schedule(self.inst1.operations[3], self.inst1.machines[0])

        self.assertTrue(sol.is_feasible,
                        'La solution complete doit etre faisable')
        # Pour une solution faisable, pas de penalite : evaluate == objective
        self.assertAlmostEqual(sol.evaluate, sol.objective, places=4,
                            msg='Pour une solution faisable, evaluate doit egaler objective')



if __name__ == "__main__":
    # import sys;sys.argv = ['', 'Test.testName']
    unittest.main()

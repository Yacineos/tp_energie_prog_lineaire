'''
Tests for the Machine class

@author: Vassilissa Lehoux
'''
import unittest

from src.scheduling.instance.machine import Machine
from src.scheduling.instance.operation import Operation


class TestMachine(unittest.TestCase):

    def setUp(self):
        self.machine = Machine(0, 15, 4, 15, 4, 1, 100)
        self.op1 = Operation(0, 0)
        self.op1.add_machine_option(0, 10, 15)
        self.op2 = Operation(0, 1)
        self.op2.add_machine_option(0, 5, 6)

    def tearDown(self):
        pass

    def testWorkingTime(self):
        self.assertEqual(self.machine.working_time, 0)
        self.machine.add_operation(self.op1, 0)
        self.assertEqual(self.machine.working_time, 100)

    def testTotalEnergyConsumption(self):
        self.machine.add_operation(self.op1, 0)
        energy = self.machine.total_energy_consumption
        self.assertAlmostEqual(energy, 24.25, places=2)


if __name__ == "__main__":
    unittest.main()
import unittest

from src.scheduling.instance.job import Job
from src.scheduling.instance.operation import Operation


class TestJob(unittest.TestCase):

    def setUp(self):
        self.job = Job(0)
        self.op1 = Operation(0, 0)
        self.op1.add_machine_option(0, 10, 15)
        self.op2 = Operation(0, 1)
        self.op2.add_machine_option(0, 5, 6)
        self.job.add_operation(self.op1)
        self.job.add_operation(self.op2)

    def tearDown(self):
        pass

    def testCompletionTime(self):
        self.assertEqual(self.job.completion_time, 0)
        self.op1.schedule(0, 0)
        self.assertEqual(self.job.completion_time, 0)
        self.op2.schedule(0, 10)
        self.assertEqual(self.job.completion_time, 15)


if __name__ == "__main__":
    unittest.main()

from typing import List, Dict
import os
import csv

from src.scheduling.instance.job import Job
from src.scheduling.instance.operation import Operation
from src.scheduling.instance.machine import Machine


class Instance(object):

    def __init__(self, instance_name):
        self._instance_name = instance_name
        self._machines: List[Machine] = []
        self._jobs: List[Job] = []
        self._operations: List[Operation] = []
        self._jobs_dict: Dict[int, Job] = {}
        self._operations_dict: Dict[int, Operation] = {}
        self._machines_dict: Dict[int, Machine] = {}

    @classmethod
    def from_file(cls, folderpath):
        inst = cls(os.path.basename(folderpath))
        with open(folderpath + os.path.sep + inst._instance_name + '_op.csv', 'r') as csv_file:
            csv_reader = csv.reader(csv_file)
            header = next(csv_reader)
            for row in csv_reader:
                job_id = int(row[0])
                op_id = int(row[1])
                machine_id = int(row[2])
                processing_time = int(row[3])
                energy_consumption = int(row[4])

                if job_id not in inst._jobs_dict:
                    job = Job(job_id)
                    inst._jobs.append(job)
                    inst._jobs_dict[job_id] = job

                if op_id not in inst._operations_dict:
                    op = Operation(job_id, op_id)
                    inst._operations.append(op)
                    inst._operations_dict[op_id] = op
                    inst._jobs_dict[job_id].add_operation(op)

                inst._operations_dict[op_id].add_machine_option(machine_id, processing_time, energy_consumption)

        with open(folderpath + os.path.sep + inst._instance_name + '_mach.csv', 'r') as csv_file:
            csv_reader = csv.reader(csv_file)
            header = next(csv_reader)
            for row in csv_reader:
                machine_id = int(row[0])
                set_up_time = int(row[1])
                set_up_energy = int(row[2])
                tear_down_time = int(row[3])
                tear_down_energy = int(row[4])
                min_consumption = int(row[5])
                end_time = int(row[6])
                machine = Machine(machine_id, set_up_time, set_up_energy,
                                  tear_down_time, tear_down_energy, min_consumption, end_time)
                inst._machines.append(machine)
                inst._machines_dict[machine_id] = machine

        return inst

    @property
    def name(self):
        return self._instance_name

    @property
    def machines(self) -> List[Machine]:
        return self._machines

    @property
    def jobs(self) -> List[Job]:
        return self._jobs

    @property
    def operations(self) -> List[Operation]:
        return self._operations

    @property
    def nb_jobs(self):
        return len(self._jobs)

    @property
    def nb_machines(self):
        return len(self._machines)

    @property
    def nb_operations(self):
        return len(self._operations)

    def reset(self):
        """Réinitialise l'instance : remet à zéro les jobs et les machines."""
        for job in self._jobs:
            job.reset()
        for machine in self._machines:
            machine.reset()

    def __str__(self):
        return f"{self.name}_M{self.nb_machines}_J{self.nb_jobs}_O{self.nb_operations}"

    def get_machine(self, machine_id) -> Machine:
        return self._machines_dict[machine_id]

    def get_job(self, job_id) -> Job:
        return self._jobs_dict[job_id]

    def get_operation(self, operation_id) -> Operation:
        return self._operations_dict[operation_id]

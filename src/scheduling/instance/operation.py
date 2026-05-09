'''
Operation of a job.
Its duration and energy consumption depends on the machine on which it is executed.
When operation is scheduled, its schedule information is updated.

@author: Vassilissa Lehoux
'''
from typing import List, Dict, Optional


class OperationScheduleInfo(object):

    def __init__(self, machine_id: int, schedule_time: int, duration: int, energy_consumption: int):
        self._machine_id = machine_id
        self._schedule_time = schedule_time
        self._duration = duration
        self._energy_consumption = energy_consumption

    @property
    def machine_id(self) -> int:
        return self._machine_id

    @property
    def schedule_time(self) -> int:
        return self._schedule_time

    @property
    def duration(self) -> int:
        return self._duration

    @property
    def energy_consumption(self) -> int:
        return self._energy_consumption

    @property
    def end_time(self) -> int:
        return self._schedule_time + self._duration


class Operation(object):

    def __init__(self, job_id, operation_id):
        self._job_id = job_id
        self._operation_id = operation_id
        self._predecessors: List['Operation'] = []
        self._successors: List['Operation'] = []
        self._schedule_info: Optional[OperationScheduleInfo] = None
        self._machine_options: Dict[int, tuple] = {}

    def add_machine_option(self, machine_id: int, processing_time: int, energy_consumption: int):
        self._machine_options[machine_id] = (processing_time, energy_consumption)

    @property
    def machine_options(self) -> Dict[int, tuple]:
        return self._machine_options

    def __str__(self):
        base_str = f"O{self.operation_id}_J{self.job_id}"
        if self._schedule_info:
            return base_str + f"_M{self.assigned_to}_ci{self.processing_time}_e{self.energy}"
        else:
            return base_str

    def __repr__(self):
        return str(self)

    def reset(self):
        self._schedule_info = None

    def add_predecessor(self, operation):
        self._predecessors.append(operation)

    def add_successor(self, operation):
        self._successors.append(operation)

    @property
    def operation_id(self) -> int:
        return self._operation_id

    @property
    def job_id(self) -> int:
        return self._job_id

    @property
    def predecessors(self) -> List:
        return self._predecessors

    @property
    def successors(self) -> List:
        return self._successors

    @property
    def assigned(self) -> bool:
        return self._schedule_info is not None

    @property
    def assigned_to(self) -> int:
        if self._schedule_info:
            return self._schedule_info.machine_id
        return -1

    @property
    def processing_time(self) -> int:
        if self._schedule_info:
            return self._schedule_info.duration
        return -1

    @property
    def start_time(self) -> int:
        if self._schedule_info:
            return self._schedule_info.schedule_time
        return -1

    @property
    def end_time(self) -> int:
        if self._schedule_info:
            return self._schedule_info.end_time
        return -1

    @property
    def energy(self) -> int:
        if self._schedule_info:
            return self._schedule_info.energy_consumption
        return -1

    def is_ready(self, at_time) -> bool:
        for pred in self._predecessors:
            if not pred.assigned or pred.end_time > at_time:
                return False
        return True

    def schedule(self, machine_id: int, at_time: int, check_success=True) -> bool:
        if check_success:
            if not self.is_ready(at_time):
                return False
        if machine_id not in self._machine_options:
            return False
        pt, ec = self._machine_options[machine_id]
        self._schedule_info = OperationScheduleInfo(machine_id, at_time, pt, ec)
        return True

    @property
    def min_start_time(self) -> int:
        if not self._predecessors:
            return 0
        return max(pred.end_time for pred in self._predecessors if pred.assigned)

    def schedule_at_min_time(self, machine_id: int, min_time: int) -> bool:
        actual_min = max(min_time, self.min_start_time)
        return self.schedule(machine_id, actual_min, check_success=False)

from typing import List
from src.scheduling.instance.operation import Operation


class Machine(object):

    def __init__(self, machine_id: int, set_up_time: int, set_up_energy: int, tear_down_time: int,
                 tear_down_energy: int, min_consumption: int, end_time: int):
        self._machine_id = machine_id
        self._set_up_time = set_up_time
        self._set_up_energy = set_up_energy
        self._tear_down_time = tear_down_time
        self._tear_down_energy = tear_down_energy
        self._min_consumption = min_consumption
        self._end_time = end_time
        self._scheduled_operations: List[Operation] = []
        self._start_times: List[int] = []
        self._stop_times: List[int] = []
        self._is_on = False

    def reset(self):
        self._scheduled_operations = []
        self._start_times = []
        self._stop_times = []
        self._is_on = False

    @property
    def set_up_time(self) -> int:
        return self._set_up_time

    @property
    def set_up_energy(self) -> int:
        return self._set_up_energy

    @property
    def tear_down_time(self) -> int:
        return self._tear_down_time

    @property
    def tear_down_energy(self) -> int:
        return self._tear_down_energy

    @property
    def min_consumption(self) -> int:
        return self._min_consumption

    @property
    def end_time_limit(self) -> int:
        return self._end_time

    @property
    def machine_id(self) -> int:
        return self._machine_id

    @property
    def scheduled_operations(self) -> List:
        return self._scheduled_operations

    @property
    def available_time(self) -> int:
        if self._scheduled_operations:
            return self._scheduled_operations[-1].end_time
        if self._start_times:
            return self._start_times[-1] + self._set_up_time
        return 0

    def start(self, at_time: int):
        self._start_times.append(at_time)
        self._is_on = True

    def add_operation(self, operation: Operation, start_time: int) -> int:
        if not self._is_on:
            machine_start = max(0, start_time - self._set_up_time)
            self.start(machine_start)
            actual_start = machine_start + self._set_up_time
        else:
            actual_start = max(start_time, self.available_time)

        operation.schedule(self._machine_id, actual_start, check_success=False)
        self._scheduled_operations.append(operation)
        return actual_start

    def stop(self, at_time):
        self._stop_times.append(at_time)
        self._is_on = False

    @property
    def working_time(self) -> int:
        if not self._start_times:
            return 0
        return self._end_time - self._start_times[0]

    @property
    def start_times(self) -> List[int]:
        return sorted(self._start_times)

    @property
    def stop_times(self) -> List[int]:
        if len(self._start_times) > len(self._stop_times):
            return sorted(self._stop_times + [self._end_time])
        return sorted(self._stop_times)

    @property
    def total_energy_consumption(self) -> float:
        total = 0.0
        starts = self.start_times
        stops = self.stop_times
        for i in range(len(starts)):
            total += self._set_up_energy
            if i < len(stops):
                total += self._tear_down_energy
                on_start = starts[i] + self._set_up_time
                off_start = stops[i]
                active_window = off_start - on_start
                op_time = 0
                for op in self._scheduled_operations:
                    if op.start_time >= on_start and op.end_time <= off_start:
                        op_time += op.processing_time
                idle_time = active_window - op_time
                total += self._min_consumption * idle_time / 60.0

        for op in self._scheduled_operations:
            total += op.energy

        return total

    def __str__(self):
        return f"M{self.machine_id}"

    def __repr__(self):
        return str(self)

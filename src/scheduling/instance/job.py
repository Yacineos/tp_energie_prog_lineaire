from typing import List, Optional

from src.scheduling.instance.operation import Operation


class Job(object):

    def __init__(self, job_id: int):
        self._job_id = job_id
        self._operations: List[Operation] = []
        self._next_op_index = 0

    @property
    def job_id(self) -> int:
        return self._job_id

    def reset(self):
        self._next_op_index = 0
        for op in self._operations:
            op.reset()

    @property
    def operations(self) -> List[Operation]:
        return self._operations

    @property
    def next_operation(self) -> Optional[Operation]:
        if self._next_op_index < len(self._operations):
            return self._operations[self._next_op_index]
        return None

    def schedule_operation(self):
        self._next_op_index += 1

    @property
    def planned(self):
        return self._next_op_index >= len(self._operations)

    @property
    def operation_nb(self) -> int:
        return len(self._operations)

    def add_operation(self, operation: Operation):
        if self._operations:
            last_op = self._operations[-1]
            last_op.add_successor(operation)
            operation.add_predecessor(last_op)
        self._operations.append(operation)

    @property
    def completion_time(self) -> int:
        if not self._operations:
            return 0
        last = self._operations[-1]
        if last.assigned:
            return last.end_time
        return 0

from typing import List
from matplotlib import pyplot as plt
from src.scheduling.instance.instance import Instance
from src.scheduling.instance.operation import Operation

from matplotlib import colormaps
from src.scheduling.instance.machine import Machine


class Solution(object):

    WEIGHT_ENERGY = 0.5
    WEIGHT_CMAX = 0.3
    WEIGHT_SUM_CI = 0.2
    PENALTY_INFEASIBLE = 1e6

    def __init__(self, instance: Instance):
        self._instance = instance

    @property
    def inst(self):
        return self._instance

    def reset(self):
        for job in self._instance.jobs:
            job.reset()
        for machine in self._instance.machines:
            machine.reset()

    @property
    def is_feasible(self) -> bool:
        for op in self._instance.operations:
            if not op.assigned:
                return False
        for job in self._instance.jobs:
            ops = job.operations
            for i in range(len(ops) - 1):
                if ops[i].end_time > ops[i + 1].start_time:
                    return False
        for machine in self._instance.machines:
            if not machine.scheduled_operations:
                continue
            last_end = max(op.end_time for op in machine.scheduled_operations)
            if last_end + machine.tear_down_time > machine.end_time_limit:
                return False
        for machine in self._instance.machines:
            ops_sorted = sorted(machine.scheduled_operations, key=lambda o: o.start_time)
            for i in range(len(ops_sorted) - 1):
                if ops_sorted[i].end_time > ops_sorted[i + 1].start_time:
                    return False
        return True

    @property
    def evaluate(self) -> float:
        obj = self.objective
        if not self.is_feasible:
            violations = 0
            for op in self._instance.operations:
                if not op.assigned:
                    violations += 1
            for job in self._instance.jobs:
                ops = job.operations
                for i in range(len(ops) - 1):
                    if ops[i].assigned and ops[i + 1].assigned:
                        if ops[i].end_time > ops[i + 1].start_time:
                            violations += 1
            for machine in self._instance.machines:
                if machine.scheduled_operations:
                    last_end = max(op.end_time for op in machine.scheduled_operations)
                    if last_end + machine.tear_down_time > machine.end_time_limit:
                        violations += 1
            obj += self.PENALTY_INFEASIBLE * max(1, violations)
        return obj

    @property
    def objective(self) -> float:
        return (self.WEIGHT_ENERGY * self.total_energy_consumption
                + self.WEIGHT_CMAX * self.cmax
                + self.WEIGHT_SUM_CI * self.sum_ci)

    @property
    def cmax(self) -> int:
        if not self._instance.jobs:
            return 0
        return max(job.completion_time for job in self._instance.jobs)

    @property
    def sum_ci(self) -> int:
        return sum(job.completion_time for job in self._instance.jobs)

    @property
    def total_energy_consumption(self) -> float:
        return sum(m.total_energy_consumption for m in self._instance.machines
                   if m.scheduled_operations or m.start_times)

    def __str__(self) -> str:
        return f"Sol({self._instance.name}) feasible={self.is_feasible} obj={self.objective:.2f}"

    def to_csv(self, filepath: str):
        """Exporte la solution au format CSV."""
        import csv
        with open(filepath, 'w', newline='') as f:
            writer = csv.writer(f)
            writer.writerow(['job', 'operation', 'machine', 'start_time', 'end_time',
                           'processing_time', 'energy_consumption'])
            for op in self._instance.operations:
                if op.assigned:
                    writer.writerow([
                        op.job_id, op.operation_id, op.assigned_to,
                        op.start_time, op.end_time,
                        op.processing_time, op.energy
                    ])

    @classmethod
    def from_csv(cls, filepath: str, instance: 'Instance') -> 'Solution':
        """Charge une solution depuis un fichier CSV."""
        import csv
        sol = cls(instance)
        sol.reset()

        with open(filepath, 'r') as f:
            reader = csv.DictReader(f)
            rows = []
            for row in reader:
                rows.append({
                    'job_id': int(row['job']),
                    'operation_id': int(row['operation']),
                    'machine_id': int(row['machine']),
                    'start_time': int(row['start_time'])
                })

            # Trier par start_time garantit que les opérations sont planifiées
            # dans l'ordre de leur déroulement temporel (nécessaire pour respecter
            # la contrainte d'ordre/précédence).
            rows.sort(key=lambda r: r['start_time'])

            for r in rows:
                op = instance.get_operation(r['operation_id'])
                mach = instance.get_machine(r['machine_id'])
                sol.schedule(op, mach)

        return sol


    @property
    def available_operations(self) -> List[Operation]:
        available = []
        for job in self._instance.jobs:
            op = job.next_operation
            if op is not None and not op.assigned:
                available.append(op)
        return available

    @property
    def all_operations(self) -> List[Operation]:
        return self._instance.operations

    def schedule(self, operation: Operation, machine: Machine):
        assert(operation in self.available_operations)
        min_start = operation.min_start_time if operation.predecessors else 0
        actual_start = machine.add_operation(operation, min_start)
        job = self._instance.get_job(operation.job_id)
        job.schedule_operation()

    def gantt(self, colormapname):
        fig, ax = plt.subplots()
        colormap = colormaps[colormapname]
        for machine in self.inst.machines:
            machine_operations = sorted(machine.scheduled_operations, key=lambda op: op.start_time)
            for operation in machine_operations:
                operation_start = operation.start_time
                operation_end = operation.end_time
                operation_duration = operation_end - operation_start
                operation_label = f"O{operation.operation_id}_J{operation.job_id}"

                color_index = operation.job_id + 2
                if color_index >= colormap.N:
                    color_index = color_index % colormap.N
                color = colormap(color_index)

                ax.broken_barh(
                    [(operation_start, operation_duration)],
                    (machine.machine_id - 0.4, 0.8),
                    facecolors=color,
                    edgecolor='black'
                )

                middle_of_operation = operation_start + operation_duration / 2
                ax.text(
                    middle_of_operation,
                    machine.machine_id,
                    operation_label,
                    rotation=90,
                    ha='center',
                    va='center',
                    fontsize=8
                )
            set_up_time = machine.set_up_time
            tear_down_time = machine.tear_down_time
            for (start, stop) in zip(machine.start_times, machine.stop_times):
                start_label = "set up"
                stop_label = "tear down"
                ax.broken_barh(
                    [(start, set_up_time)],
                    (machine.machine_id - 0.4, 0.8),
                    facecolors=colormap(0),
                    edgecolor='black'
                )
                ax.broken_barh(
                    [(stop, tear_down_time)],
                    (machine.machine_id - 0.4, 0.8),
                    facecolors=colormap(1),
                    edgecolor='black'
                )
                ax.text(
                    start + set_up_time / 2.0,
                    machine.machine_id,
                    start_label,
                    rotation=90,
                    ha='center',
                    va='center',
                    fontsize=8
                )
                ax.text(
                    stop + tear_down_time / 2.0,
                    machine.machine_id,
                    stop_label,
                    rotation=90,
                    ha='center',
                    va='center',
                    fontsize=8
                )

        fig = ax.figure
        fig.set_size_inches(12, 6)

        ax.set_yticks(range(self._instance.nb_machines))
        ax.set_yticklabels([f'M{machine_id+1}' for machine_id in range(self.inst.nb_machines)])
        ax.set_xlabel('Time')
        ax.set_ylabel('Machine')
        ax.set_title('Gantt Chart')
        ax.grid(True)

        return plt

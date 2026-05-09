from typing import Dict

from src.scheduling.instance.instance import Instance
from src.scheduling.solution import Solution


class Heuristic(object):

    def __init__(self, params: Dict=dict()):
        self._params = params

    def run(self, instance: Instance, params: Dict=dict()) -> Solution:
        raise NotImplementedError

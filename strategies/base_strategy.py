
from abc import ABC, abstractmethod


class SortStrategy(ABC):

    @abstractmethod
    def get_order_clause(self):
        pass

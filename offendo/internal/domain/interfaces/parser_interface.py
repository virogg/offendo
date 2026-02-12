from abc import ABC, abstractmethod
from typing import Any

class IParser(ABC):
    @abstractmethod
    def parse(self, code: str) -> Any:
        pass

    @abstractmethod
    def get_language(self) -> str:
        pass
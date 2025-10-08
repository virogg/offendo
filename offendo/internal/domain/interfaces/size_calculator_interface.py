from abc import ABC, abstractmethod
import numpy as np
from offendo.internal.domain.entities.byte_range import ByteRange


class ISizeCalculator(ABC):
    """Interface for calculating code size metrics."""

    @abstractmethod
    def preprocess(self, code_bytes: bytes) -> np.ndarray:
        pass

    @abstractmethod
    def calculate(self, preprocessed_data: np.ndarray, byte_range: ByteRange) -> int:
        pass

    @abstractmethod
    def calculate_direct(self, text: str) -> int:
        pass

    @abstractmethod
    def get_metric_name(self) -> str:
        pass
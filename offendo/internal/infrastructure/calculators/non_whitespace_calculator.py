import string
import numpy as np
from offendo.internal.domain.entities.byte_range import ByteRange
from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator

class NonWhitespaceCalculator(ISizeCalculator):
    def preprocess(self, code_bytes: bytes) -> np.ndarray:
        whitespace_bytes = tuple(ord(x) for x in string.whitespace)
        is_nws = np.array([x not in whitespace_bytes for x in code_bytes])
        is_nws_cumsum = np.cumsum(is_nws)
        nws_cumsum = np.concatenate([[0], is_nws_cumsum])
        return nws_cumsum

    def calculate(self, preprocessed_data: np.ndarray, byte_range: ByteRange) -> int:
        return int(preprocessed_data[byte_range.stop] - preprocessed_data[byte_range.start])

    def calculate_direct(self, text: str) -> int:
        return sum(1 for x in text if x not in string.whitespace)

    def get_metric_name(self) -> str:
        return "non-ws"
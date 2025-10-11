import string
import numpy as np
from offendo.internal.domain.entities.byte_range import ByteRange
from offendo.internal.domain.interfaces.size_calculator_interface import ISizeCalculator

class WordCalculator(ISizeCalculator):
    def preprocess(self, code_bytes: bytes) -> np.ndarray:
        whitespace_bytes = tuple(ord(x) for x in string.whitespace)
        is_whitespace = np.array([x in whitespace_bytes for x in code_bytes])

        # Find word boundaries
        is_word_start = np.zeros(len(code_bytes) + 1, dtype=bool)

        if len(code_bytes) > 0:
            # First character is word start if not whitespace
            is_word_start[0] = not is_whitespace[0]

            # Other positions are word starts if previous was whitespace and current is not
            for i in range(1, len(code_bytes)):
                is_word_start[i] = is_whitespace[i - 1] and not is_whitespace[i]

        # Cumulative sum
        word_cumsum = np.cumsum(is_word_start)
        # Prepend 0 so that cumsum[i] represents word count up to (but not including) position i
        word_cumsum = np.concatenate([[0], word_cumsum])
        return word_cumsum

    def calculate(self, preprocessed_data: np.ndarray, byte_range: ByteRange) -> int:
        return int(preprocessed_data[byte_range.stop] - preprocessed_data[byte_range.start])

    def calculate_direct(self, text: str) -> int:
        if not text:
            return 0
        return len(text.split())

    def get_metric_name(self) -> str:
        return "words"
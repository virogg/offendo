import numpy as np
from offendo.internal.infrastructure.calculators.line_calculator import LineCalculator
from offendo.internal.domain.entities.byte_range import ByteRange


class TestLineCalculator:
    def test_preprocess_simple_text(self):
        calculator = LineCalculator()
        code = b"hello\nworld\n"
        result = calculator.preprocess(code)

        assert isinstance(result, np.ndarray)
        # 2 newlines
        assert result[-1] == 2

    def test_preprocess_no_newlines(self):
        calculator = LineCalculator()
        code = b"hello world"
        result = calculator.preprocess(code)

        # No newlines
        assert result[-1] == 0

    def test_calculate_with_byte_range(self):
        calculator = LineCalculator()
        code = b"line1\nline2\nline3"
        preprocessed = calculator.preprocess(code)

        # First 6 bytes: "line1\n" = 1 newline + 1 = 2 lines
        byte_range = ByteRange(0, 6)
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 2

        # Bytes 6-12: "line2\n" = 1 newline + 1 = 2 lines
        byte_range = ByteRange(6, 12)
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 2

        # Full range: 2 newlines + 1 = 3 lines
        byte_range = ByteRange(0, len(code))
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 3

    def test_calculate_direct(self):
        calculator = LineCalculator()

        assert calculator.calculate_direct("hello") == 1
        assert calculator.calculate_direct("hello\nworld") == 2
        assert calculator.calculate_direct("line1\nline2\nline3") == 3
        assert calculator.calculate_direct("") == 0

    def test_calculate_direct_trailing_newline(self):
        calculator = LineCalculator()

        # "hello\n" has 1 newline, so 2 lines
        assert calculator.calculate_direct("hello\n") == 2

    def test_get_metric_name(self):
        calculator = LineCalculator()
        assert calculator.get_metric_name() == "lines"

    def test_empty_code(self):
        calculator = LineCalculator()
        code = b""
        preprocessed = calculator.preprocess(code)

        assert len(preprocessed) == 1
        assert preprocessed[0] == 0

        # Empty text has 0 lines
        assert calculator.calculate_direct("") == 0

    def test_single_line_no_newline(self):
        calculator = LineCalculator()
        code = b"single line"
        preprocessed = calculator.preprocess(code)

        byte_range = ByteRange(0, len(code))
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 1
import numpy as np
from offendo.internal.infrastructure.calculators.non_whitespace_calculator import NonWhitespaceCalculator
from offendo.internal.domain.entities.byte_range import ByteRange


class TestNonWhitespaceCalculator:
    def test_preprocess_simple_text(self):
        calculator = NonWhitespaceCalculator()
        code = b"hello world"
        result = calculator.preprocess(code)

        assert isinstance(result, np.ndarray)
        # "hello world" has 10 non-whitespace chars
        assert result[-1] == 10

    def test_preprocess_with_newlines(self):
        calculator = NonWhitespaceCalculator()
        code = b"hello\nworld"
        result = calculator.preprocess(code)

        # "hello\nworld" has 10 non-whitespace chars (newline is whitespace)
        assert result[-1] == 10

    def test_preprocess_with_tabs(self):
        calculator = NonWhitespaceCalculator()
        code = b"hello\tworld"
        result = calculator.preprocess(code)

        # "hello\tworld" has 10 non-whitespace chars
        assert result[-1] == 10

    def test_preprocess_only_whitespace(self):
        calculator = NonWhitespaceCalculator()
        code = b"   \n\t  "
        result = calculator.preprocess(code)

        # All whitespace, so 0 non-whitespace chars
        assert result[-1] == 0

    def test_calculate_with_byte_range(self):
        calculator = NonWhitespaceCalculator()
        code = b"hello world"
        preprocessed = calculator.preprocess(code)

        # "hello" is 5 non-whitespace chars at bytes 0-5
        byte_range = ByteRange(0, 5)
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 5

        # " world" is 5 non-whitespace chars at bytes 5-11
        byte_range = ByteRange(5, 11)
        size = calculator.calculate(preprocessed, byte_range)
        assert size == 5

    def test_calculate_full_range(self):
        calculator = NonWhitespaceCalculator()
        code = b"def foo():\n    pass"
        preprocessed = calculator.preprocess(code)

        byte_range = ByteRange(0, len(code))
        size = calculator.calculate(preprocessed, byte_range)

        # Count non-whitespace in "def foo():\n    pass"
        # d,e,f,f,o,o,(,),:,p,a,s,s = 13 chars
        assert size == 13

    def test_calculate_direct(self):
        calculator = NonWhitespaceCalculator()

        assert calculator.calculate_direct("hello") == 5
        assert calculator.calculate_direct("hello world") == 10
        assert calculator.calculate_direct("   hello   ") == 5
        assert calculator.calculate_direct("def foo():\n    pass") == 13
        assert calculator.calculate_direct("   \n\t  ") == 0

    def test_get_metric_name(self):
        calculator = NonWhitespaceCalculator()
        assert calculator.get_metric_name() == "non-ws"

    def test_empty_code(self):
        calculator = NonWhitespaceCalculator()
        code = b""
        preprocessed = calculator.preprocess(code)

        assert len(preprocessed) == 1
        assert preprocessed[0] == 0
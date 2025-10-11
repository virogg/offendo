"""Shared test fixtures and configuration."""
import pytest


@pytest.fixture
def sample_python_code():
    """Sample Python code for testing."""
    return '''def hello():
    print("Hello, World!")

def add(a, b):
    return a + b

class Calculator:
    def multiply(self, x, y):
        return x * y
'''


@pytest.fixture
def sample_python_code_with_try_catch():
    """Sample Python code with try-catch for semantic grouping tests."""
    return '''def process_data():
    try:
        result = compute()
        return result
    except ValueError:
        return None
    finally:
        cleanup()
'''


@pytest.fixture
def sample_python_code_with_decorators():
    """Sample Python code with decorators."""
    return '''@decorator1
@decorator2
def my_function():
    pass

@property
def my_property(self):
    return self._value
'''


@pytest.fixture
def sample_java_code():
    """Sample Java code for testing."""
    return '''public class Calculator {
    public int add(int a, int b) {
        return a + b;
    }

    public int multiply(int x, int y) {
        return x * y;
    }
}
'''
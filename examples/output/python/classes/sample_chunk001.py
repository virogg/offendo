@dataclass
class DataProcessor:
    """A class for processing data."""

    def __init__(self, name):
        self.name = name
        self.data = []

    def add_data(self, item):
        """Add an item to the data list."""
        self.data.append(item)
        return True

    def process(self):
        """Process all data items."""
        results = []
        for item in self.data:
            try:
                result = item * 2
                results.append(result)
            except Exception as e:
                print(f"Error processing {item}: {e}")
        return results

    def analyze(self):
        """Analyze the data."""
        if len(self.data) == 0:
            return None

        total = sum(self.data)
        average = total / len(self.data)
        return average
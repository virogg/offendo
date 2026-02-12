"""Sample Python code for testing Offendo."""
from dataclasses import dataclass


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


class ReportGenerator:
    """Generate reports from processed data."""

    def __init__(self):
        self.reports = []

    def generate(self, data):
        """Generate a report from data."""
        report = {
            'count': len(data),
            'total': sum(data),
            'average': sum(data) / len(data) if data else 0
        }
        self.reports.append(report)
        return report

    def export_reports(self, filename):
        """Export all reports to a file."""
        with open(filename, 'w') as f:
            for report in self.reports:
                f.write(str(report) + '\n')


def helper_function(x, y):
    """A simple helper function."""
    return x + y


def main():
    """Main function."""
    processor = DataProcessor("test")
    processor.add_data(10)
    processor.add_data(20)
    processor.add_data(30)

    results = processor.process()
    print(f"Results: {results}")

    generator = ReportGenerator()
    report = generator.generate(results)
    print(f"Report: {report}")


if __name__ == '__main__':
    main()
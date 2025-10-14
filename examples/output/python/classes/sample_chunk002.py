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
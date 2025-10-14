    def generate(self, data):
        """Generate a report from data."""
        report = {
            'count': len(data),
            'total': sum(data),
            'average': sum(data) / len(data) if data else 0
        }
        self.reports.append(report)
        return report
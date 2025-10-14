    def export_reports(self, filename):
        """Export all reports to a file."""
        with open(filename, 'w') as f:
            for report in self.reports:
                f.write(str(report) + '\n')
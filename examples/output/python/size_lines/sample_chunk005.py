    def analyze(self):
        """Analyze the data."""
        if len(self.data) == 0:
            return None

        total = sum(self.data)
        average = total / len(self.data)
        return average
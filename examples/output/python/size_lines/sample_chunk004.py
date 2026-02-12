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
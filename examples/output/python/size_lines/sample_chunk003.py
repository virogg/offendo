    """A class for processing data."""

    def __init__(self, name):
        self.name = name
        self.data = []

    def add_data(self, item):
        """Add an item to the data list."""
        self.data.append(item)
        return True
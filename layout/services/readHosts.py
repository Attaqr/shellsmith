class ReadHosts:
    """A class to read the latest entry from a hosts file."""
    def __init__(self, file_path):
        self.file_path = file_path

    def read_hosts(self):
        with open(self.file_path, 'r') as file:
            lines = file.readlines()
            latestEntry = lines[-1].strip() if lines else None
        return latestEntry

        
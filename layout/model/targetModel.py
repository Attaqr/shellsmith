class TargetModel:
    def __init__(self, domain=None, ip=None):
        """A model representing a target with domain and IP address.
        Args:
            domain (str): The domain name of the target.
            ip (str): The IP address of the target.
        """
        self.domain = domain
        self.ip = ip
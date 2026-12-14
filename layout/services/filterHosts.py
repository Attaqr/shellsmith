class FilterHosts:
    """A class to filter hosts based on input data.""" 
    def filter_hosts(self, data):
        ip = []
        domain = []

        if data:
            parts = data.split()
            if parts[0].count('.') == 3: 
                ip.append(parts[0])
                domain.extend(parts[1:])
        return ip, domain
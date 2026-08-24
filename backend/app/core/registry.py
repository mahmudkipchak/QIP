class Registry:
    def __init__(self):
        self._services = {}

    def register(self, name: str, service):
        self._services[name] = service

    def get(self, name: str):
        return self._services.get(name)

    def list(self):
        return list(self._services.keys())


registry = Registry()
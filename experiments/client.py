import time
import requests

BASE = "http://127.0.0.1:5000"


class Client:
    def __init__(self, cfg, base=BASE):
        self.cfg, self.base = cfg, base
        self.s = requests.Session()
        self.token = None

    def _h(self):
        h = {"X-Defence-Config": self.cfg}
        if self.token:
            h["Authorization"] = self.token
        return h

    def post(self, path, body):
        t0 = time.perf_counter()
        r = self.s.post(self.base + path, json=body, headers=self._h(), timeout=60)
        return r, (time.perf_counter() - t0) * 1000

    def get(self, path):
        t0 = time.perf_counter()
        r = self.s.get(self.base + path, headers=self._h(), timeout=60)
        return r, (time.perf_counter() - t0) * 1000

    def login(self, username, password):
        r, ms = self.post("/login", {"username": username, "password": password})
        if r.status_code == 200 and r.json().get("ok"):
            self.token = r.json()["token"]
        return r, ms

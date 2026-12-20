"""Background resource sampler (CPU and memory) used during benchmark runs.

Measures (a) whole-machine CPU % and (b) resident memory of the application
server and mongod when they are visible as host processes. If a process is not
visible (e.g. Docker Desktop on Windows/macOS) only machine-wide figures are
reported; state this in the report.
"""
import threading, time
import psutil


def _find(match_any):
    out = []
    for p in psutil.process_iter(["pid", "name", "cmdline"]):
        try:
            text = " ".join(p.info["cmdline"] or []) + " " + (p.info["name"] or "")
            if any(m in text for m in match_any):
                out.append(p)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return out


class Sampler:
    def __init__(self, interval=0.2):
        self.interval = interval
        self._stop = threading.Event()
        self.cpu, self.mem_mb, self.mongo_mb, self.app_mb = [], [], [], []
        self.mongo = _find(["mongod"])
        self.app = _find(["waitress", "app.server"])

    @staticmethod
    def _rss(procs):
        tot = 0
        for p in procs:
            try:
                tot += p.memory_info().rss
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                pass
        return tot / 2**20

    def _loop(self):
        psutil.cpu_percent(None)
        while not self._stop.is_set():
            time.sleep(self.interval)
            self.cpu.append(psutil.cpu_percent(None))
            self.mem_mb.append((psutil.virtual_memory().total - psutil.virtual_memory().available) / 2**20)
            if self.mongo: self.mongo_mb.append(self._rss(self.mongo))
            if self.app: self.app_mb.append(self._rss(self.app))

    def __enter__(self):
        self._t = threading.Thread(target=self._loop, daemon=True); self._t.start(); return self

    def __exit__(self, *a):
        self._stop.set(); self._t.join()

    def summary(self):
        mean = lambda x: (sum(x) / len(x)) if x else float("nan")
        return dict(cpu_mean_pct=mean(self.cpu), cpu_peak_pct=max(self.cpu) if self.cpu else float("nan"),
                    sys_mem_mean_mb=mean(self.mem_mb), mongod_rss_mean_mb=mean(self.mongo_mb),
                    app_rss_mean_mb=mean(self.app_mb))

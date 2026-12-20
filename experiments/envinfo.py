"""Record the environment so every result can be tied to its conditions."""
import datetime, platform, sys
import psutil


def collect(mongo_version="unknown"):
    cpu = platform.processor() or "unknown"
    try:   # more informative on Linux
        with open("/proc/cpuinfo") as f:
            for line in f:
                if line.startswith("model name"):
                    cpu = line.split(":", 1)[1].strip(); break
    except OSError:
        pass
    libs = {}
    for m in ("flask", "pymongo", "requests", "pandas", "numpy", "scipy",
              "matplotlib", "psutil", "waitress"):
        try:
            libs[m] = __import__(m).__version__
        except Exception:
            libs[m] = "n/a"
    return {
        "date": datetime.datetime.now().isoformat(timespec="seconds"),
        "python": sys.version.split()[0], "platform": platform.platform(),
        "cpu_model": cpu, "cpu_logical_cores": psutil.cpu_count(logical=True),
        "cpu_physical_cores": psutil.cpu_count(logical=False),
        "ram_gb": round(psutil.virtual_memory().total / 2**30, 1),
        "mongo_version": mongo_version, **{f"lib_{k}": v for k, v in libs.items()},
    }


def write(path, mongo_version="unknown"):
    info = collect(mongo_version)
    with open(path, "w") as f:
        for k, v in info.items():
            f.write(f"{k}={v}\n")
    return info

"""Run institutional SQL tests only in an isolated, disposable Docker container."""
import os
import secrets
import subprocess
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
IMAGE = "postgis/postgis:16-3.7"

def docker(*args, **kwargs):
    return subprocess.run(["docker", *args], check=True, timeout=kwargs.pop("timeout", 45), **kwargs)

def main():
    # No registry pull, network access, host mounts, published ports or existing volume.
    docker("image", "inspect", IMAGE, stdout=subprocess.DEVNULL)
    name = "chi-institution-test-" + secrets.token_hex(8)
    env = {**os.environ, "POSTGRES_PASSWORD": secrets.token_urlsafe(32)}
    started = False
    try:
        docker("run", "--detach", "--rm", "--pull=never", "--network=none",
               "--name", name, "-e", "POSTGRES_PASSWORD", IMAGE,
               env=env, stdout=subprocess.DEVNULL, timeout=90)
        started = True
        for _ in range(60):
            result = subprocess.run(["docker", "exec", name, "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "postgres"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            if result.returncode == 0:
                break
            time.sleep(1)
        else:
            raise RuntimeError("Disposable database not ready")
        for relative in ("infra/migrations/016_institution.sql", "test/institution_isolation.sql"):
            docker("exec", "-i", name, "psql", "-X", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "postgres",
                   input=(ROOT / relative).read_bytes(), timeout=60)
        print("Institutional migration and isolation scenarios passed.")
    finally:
        # Unique name is controlled by this invocation, not user input.
        if started:
            subprocess.run(["docker", "rm", "-f", "-v", name], check=False, timeout=30, stdout=subprocess.DEVNULL)

if __name__ == "__main__":
    main()

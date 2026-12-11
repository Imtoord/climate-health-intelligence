"""Run institutional SQL tests only in an isolated, disposable Docker container."""
import os
import json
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
    env = {**os.environ, "POSTGRES_PASSWORD": secrets.token_urlsafe(32), "CHI_FIXTURE_PASSWORD": secrets.token_urlsafe(32)}
    client_name = name + "-client"
    client_image = docker("compose", "images", "-q", "data-api", capture_output=True, text=True).stdout.strip()
    if not client_image or "\n" in client_image:
        raise RuntimeError("Build and start the disposable Compose data-api first")
    started = False
    try:
        docker("run", "--detach", "--rm", "--pull=never", "--network=none",
               "--name", name, "-e", "POSTGRES_PASSWORD", "-e", "CHI_FIXTURE_PASSWORD", IMAGE,
               env=env, stdout=subprocess.DEVNULL, timeout=90)
        started = True
        for _ in range(60):
            result = subprocess.run(["docker", "exec", name, "pg_isready", "-h", "127.0.0.1", "-U", "postgres", "-d", "postgres"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=5)
            if result.returncode == 0:
                break
            time.sleep(1)
        else:
            raise RuntimeError("Disposable database not ready")
        for relative in ("infra/migrations/016_institution.sql", "test/institution_isolation.sql", "infra/migrations/018_identity_lookup.sql", "test/institution_identity_lookup.sql", "test/institution_backend_fixtures.sql"):
            docker("exec", "-i", name, "psql", "-X", "-v", "ON_ERROR_STOP=1", "-U", "postgres", "-d", "postgres",
                   input=(b"\\getenv fixture_password CHI_FIXTURE_PASSWORD\n" if relative.endswith("institution_backend_fixtures.sql") else b"")+(ROOT / relative).read_bytes(), timeout=60)
        # Share only the isolated database container's network namespace (loopback).
        # Stream the exact repository module and integration test; no source mounts or public ports.
        payload=json.dumps({"module":(ROOT/"services/data-platform/institution_access.py").read_text(),
            "test":(ROOT/"test/institution_access_integration.py").read_text()}).encode()
        bootstrap="import sys,json,types; p=json.load(sys.stdin); m=types.ModuleType('institution_access'); sys.modules[m.__name__]=m; exec(compile(p['module'],'institution_access.py','exec'),m.__dict__); exec(compile(p['test'],'institution_access_integration.py','exec'),{'__name__':'__main__'})"
        docker("run", "--rm", "--pull=never", "--name", client_name, "--network", "container:"+name,
            "-e", "CHI_FIXTURE_PASSWORD", "-i", "--entrypoint", "python", client_image,
            "-c", bootstrap, env=env, input=payload, timeout=60)
        print("Institutional migration, isolation and backend integration scenarios passed.")
    finally:
        # Unique name is controlled by this invocation, not user input.
        if started:
            subprocess.run(["docker", "rm", "-f", "-v", client_name], check=False, timeout=30, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            subprocess.run(["docker", "rm", "-f", "-v", name], check=False, timeout=30, stdout=subprocess.DEVNULL)

if __name__ == "__main__":
    main()

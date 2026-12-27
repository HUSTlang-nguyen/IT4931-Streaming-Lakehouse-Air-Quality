"""Deploy and check the isolated local Kubernetes demo."""

import argparse
from base64 import b64encode
from collections.abc import Iterator
from contextlib import ExitStack, contextmanager
import json
import os
from pathlib import Path
import shutil
import socket
import subprocess
import time

from dotenv import dotenv_values, set_key

from air_quality.dashboard import provision
from air_quality.operations import prepare_credentials, query_trino, wait_for_http

FOLDER = Path(__file__).resolve().parent
ROOT = FOLDER.parents[1]
LOCAL = ROOT / "artifacts/local/k8s"
CLUSTER = "it4931"
NAMESPACE = "air-quality"
KUBECTL = ["kubectl", "--kubeconfig", str(LOCAL / "kubeconfig"), "-n", NAMESPACE]
ENV_FILE = ROOT / ".env.k8s"
IMAGES = {
    "air-quality-minio:2025-10-15": "infra/minio/Dockerfile",
    "air-quality-superset:4.1.2": "infra/superset/Dockerfile",
    "air-quality-runtime:k8s": "infra/spark/Dockerfile",
}
SECRET_KEYS = {
    "object-store": ("MINIO_ROOT_USER", "MINIO_ROOT_PASSWORD", "TRINO_S3_USER", "TRINO_S3_PASSWORD"),
    "superset-auth": ("POSTGRES_PASSWORD", "SUPERSET_SECRET_KEY", "SUPERSET_ADMIN_USERNAME", "SUPERSET_ADMIN_PASSWORD"),
    "openaq": ("OPENAQ_API_KEY",),
}


def kubectl(*arguments: str) -> None:
    subprocess.run([*KUBECTL, *arguments], check=True)


def up(kind: str, source_env: Path) -> None:
    """Create or reuse an isolated cluster, then deploy its service groups in order."""
    LOCAL.mkdir(parents=True, exist_ok=True)
    prepare_credentials(ENV_FILE)
    values = dotenv_values(ENV_FILE)
    api_key = (values.get("OPENAQ_API_KEY") or os.environ.get("OPENAQ_API_KEY")
               or dotenv_values(source_env).get("OPENAQ_API_KEY"))
    if not api_key:
        raise ValueError("Set OPENAQ_API_KEY in .env.k8s or pass an existing --source-env.")
    if not values.get("OPENAQ_API_KEY"):
        set_key(str(ENV_FILE), "OPENAQ_API_KEY", api_key)
    values["OPENAQ_API_KEY"] = api_key
    clusters = subprocess.check_output([kind, "get", "clusters"], text=True).splitlines()
    if CLUSTER not in clusters:
        subprocess.run([kind, "create", "cluster", "--name", CLUSTER, "--config", str(FOLDER / "kind.yaml"),
                        "--kubeconfig", str(LOCAL / "kubeconfig"), "--wait", "180s"], check=True)
    else:
        subprocess.run([kind, "export", "kubeconfig", "--name", CLUSTER, "--kubeconfig",
                        str(LOCAL / "kubeconfig")], check=True)
    kubectl("wait", "--for=condition=Ready", "node", "--all", "--timeout=180s")
    # Compare the node's manifest digests with Docker Desktop's image IDs so
    # repeat deployments do not export large image archives unnecessarily.
    output = subprocess.check_output(["docker", "exec", f"{CLUSTER}-control-plane", "ctr",
                                      "--namespace", "k8s.io", "images", "list"], text=True)
    node_images = {row.split()[0]: row.split()[2] for row in output.splitlines()[1:] if row.strip()}
    to_load = []
    for image, dockerfile in IMAGES.items():
        command = ["docker", "image", "inspect", "--format", "{{.Id}}", image]
        inspected = subprocess.run(command, capture_output=True, text=True)
        if inspected.returncode:
            subprocess.run(["docker", "build", "-f", dockerfile, "-t", image, "."], cwd=ROOT, check=True)
            image_id = subprocess.check_output(command, text=True).strip()
        else:
            image_id = inspected.stdout.strip()
        if node_images.get(f"docker.io/library/{image}") != image_id:
            to_load.append(image)
    if to_load:
        subprocess.run([kind, "load", "docker-image", *to_load, "--name", CLUSTER], check=True)
    kubectl("apply", "-f", str(FOLDER / "namespace.yaml"))
    for name, keys in SECRET_KEYS.items():
        data = {key: b64encode((values.get(key) or os.environ[key]).encode()).decode() for key in keys}
        secret = {"apiVersion": "v1", "kind": "Secret", "metadata": {"name": name, "namespace": NAMESPACE},
                  "type": "Opaque", "data": data}
        subprocess.run([*KUBECTL, "apply", "--server-side", "-f", "-"], input=json.dumps(secret),
                       text=True, check=True)
    configs = {
        "minio-bootstrap": ["infra/minio/provision_access.py", "policy.json=infra/minio/trino-readonly-policy.json"],
        "trino-config": ["infra/trino/access-control.properties", "infra/trino/rules.json",
                         "infra/trino/config.properties", "infra/trino/jvm.config", "infra/trino/catalog/iceberg.properties"],
    }
    for name, files in configs.items():
        manifest = subprocess.check_output([*KUBECTL, "create", "configmap", name, "--dry-run=client", "-o", "yaml",
                                            *(f"--from-file={file}" for file in files)], cwd=ROOT)
        subprocess.run([*KUBECTL, "apply", "--server-side", "-f", "-"], input=manifest, check=True)
    kubectl("apply", "-f", str(FOLDER / "storage.yaml"))
    kubectl("wait", "--for=condition=Available", "deployment/redis", "deployment/kafka", "deployment/minio",
            "deployment/postgres", "deployment/catalog", "--timeout=480s")
    kubectl("apply", "-f", str(FOLDER / "bootstrap.yaml"))
    kubectl("wait", "--for=condition=Complete", "job/minio-reader", "job/kafka-live-topic", "--timeout=240s")
    kubectl("apply", "-f", str(FOLDER / "analytics.yaml"), "-f", str(FOLDER / "pipeline.yaml"))
    kubectl("wait", "--for=condition=Available", "deployment", "--all", "--timeout=600s")
    kubectl("get", "pods,pvc")


@contextmanager
def forward(service: str, port: int, target: int) -> Iterator[None]:
    """Keep the existing dashboard provisioner on its expected loopback ports."""
    with socket.socket() as probe:
        if probe.connect_ex(("127.0.0.1", port)) == 0:
            raise RuntimeError(f"Local port {port} is in use. Stop its listener before provisioning.")
    process = subprocess.Popen([*KUBECTL, "port-forward", "--address=localhost", f"service/{service}", f"{port}:{target}"],
                               stdout=subprocess.DEVNULL)
    try:
        yield
    finally:
        process.terminate()
        process.wait(timeout=10)


def dashboard() -> None:
    """Wait for live Iceberg rows and provision the Superset dashboard."""
    with ExitStack() as stack:
        stack.enter_context(forward("superset", 18088, 8088))
        stack.enter_context(forward("trino", 18080, 8080))
        wait_for_http("http://localhost:18088/health")
        wait_for_http("http://localhost:18080/v1/info")
        for _ in range(36):
            schemas = query_trino("SHOW SCHEMAS FROM iceberg")["data"]
            if ["live"] in schemas and ["hourly"] in query_trino("SHOW TABLES FROM iceberg.live")["data"]:
                counts = query_trino("SELECT sensor_id, count(value) FROM iceberg.live.hourly GROUP BY 1 ORDER BY 1")["data"]
                if any(count for _, count in counts):
                    result = provision(ENV_FILE, output_dir=LOCAL / "dashboard")
                    print(json.dumps({"hourly_observations": counts, "charts": len(result["chart_ids"]),
                                      "url": "http://127.0.0.1:18089/superset/dashboard/air-quality-hanoi/"}))
                    return
            time.sleep(10)
        raise RuntimeError("Trino did not find live hourly observations within the verification window.")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["up", "dashboard"])
    parser.add_argument("--kind", default=shutil.which("kind") or str(LOCAL / "tools/kind.exe"))
    parser.add_argument("--source-env", type=Path, default=ROOT / ".env")
    args = parser.parse_args()
    if args.action == "up":
        up(args.kind, args.source_env)
    else:
        dashboard()


if __name__ == "__main__":
    main()

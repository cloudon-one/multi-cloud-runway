"""Validate shared inputs without printing credential values."""
import sys

from lib import loaders


def walk(node, path=""):
    if isinstance(node, dict):
        for key, value in node.items():
            yield path, key, value
            yield from walk(value, f"{path}.{key}")
    elif isinstance(node, list):
        for i, item in enumerate(node):
            yield from walk(item, f"{path}[{i}]")


def violations(aws, gcp):
    for path, key, value in walk(gcp):
        if key in {"user_password", "password", "datadog_api_key", "datadog_app_key"}:
            yield f"{path}.{key} must not be stored in shared configuration"
        if key in {"roles/owner", "roles/editor"} and value:
            yield f"{path} grants a basic role"
        if key == "svc-sql":
            inputs = value["inputs"]
            ip = inputs["ip_configuration"]
            if ip["ipv4_enabled"] is not False or ip.get("ssl_mode") not in {
                "ENCRYPTED_ONLY", "TRUSTED_CLIENT_CERTIFICATE_REQUIRED"
            }:
                yield f"{path} requires private SQL and TLS"
            for flag in inputs.get("database_flags", []):
                if flag["name"] == "autovacuum" and flag["value"] != "on":
                    yield f"{path} disables autovacuum"
    for env, group in gcp["envs"].items():
        if env == "global":
            continue
        for region in group:
            if not (loaders.GCP_ENVS / env / region).is_dir():
                yield f"Missing stack directory for {env}/{region}"
    for env, config in aws["Environments"].items():
        resources = config["Resources"]
        if "aurora" in resources:
            for cluster in resources["aurora"]["inputs"]["aurora_clusters"]:
                if cluster.get("storage_encrypted") is not True:
                    yield f"{env} requires encrypted Aurora storage"
        if "eks" in resources:
            eks = resources["eks"]["inputs"]
            if (eks.get("cluster_endpoint_public_access") is not False or
                    eks.get("cluster_endpoint_private_access") is not True):
                yield f"{env} requires a private EKS endpoint"
            if any(pool.get("ami_type", "").startswith("AL2_")
                   for pool in eks["eks_managed_node_groups"]):
                yield f"{env} uses retired AL2 node images"


if __name__ == "__main__":
    failures = list(violations(loaders.load_aws_vars(), loaders.load_gcp_vars()))
    for failure in failures:
        print(failure, file=sys.stderr)
    print(f"Shared settings: {len(failures)} violations")
    sys.exit(bool(failures))

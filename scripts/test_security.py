"""Regression cases for inputs and scanner failures. No cloud credentials needed."""
import json
import runpy
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

from lib import loaders

HERE = Path(__file__).parent
validate = runpy.run_path(str(HERE / "validate-settings.py"))["violations"]
gate = runpy.run_path(str(HERE / "security-gate.py"))


class InputTests(unittest.TestCase):
    def setUp(self):
        self.aws = loaders.load_aws_vars()
        self.gcp = loaders.load_gcp_vars()

    def test_insecure_inputs(self):
        dev = self.aws["Environments"]["us-dev"]["Resources"]
        dev["aurora"]["inputs"]["aurora_clusters"][0]["storage_encrypted"] = False
        dev["eks"]["inputs"]["cluster_endpoint_public_access"] = True
        sql = self.gcp["envs"]["prod"]["us"]["resources"]["svc-sql"]["inputs"]
        sql["ip_configuration"]["ssl_mode"] = "ALLOW_UNENCRYPTED_AND_ENCRYPTED"
        self.assertEqual(len(list(validate(self.aws, self.gcp))), 3)

    def test_even_short_literals_fail_without_disclosure(self):
        self.gcp["example"] = [{"user_password": "x123"}]  # pragma: allowlist secret (negative fixture)
        findings = list(validate(self.aws, self.gcp))
        self.assertEqual(len(findings), 1)
        self.assertNotIn("x123", findings[0])

    def test_missing_targets_block_cloud_changes(self):
        hook = loaders.AWS_ROOT / "security/scp/validate-targets.sh"
        result = subprocess.run(["bash", str(hook)], env={}, capture_output=True)
        self.assertEqual(result.returncode, 1)
        self.assertIn(b"SCP_ROOT", result.stderr)


class ScannerTests(unittest.TestCase):
    def test_registry_exception_requires_exact_release(self):
        check = {"check_id": "CKV_TF_1", "file_path": "/main.tf", "resource": "sample"}
        for version, accepted in [("1.2.3", True), ("~> 1.2", False)]:
            check["code_block"] = [[1, 'source = "vendor/example/google"\n'],
                                   [2, f'version = "{version}"\n']]
            self.assertEqual(gate["checkov_key"](check).endswith("vendor/example/google"), accepted)

    def test_scanner_errors_block(self):
        clean = subprocess.CompletedProcess([], 0, '{"results":[]}')
        broken = subprocess.CompletedProcess([], 2, "invalid")
        ok = subprocess.CompletedProcess([], 0, json.dumps({
            "summary": {"resource_count": 1, "failed": 0, "parsing_errors": 0},
            "results": {"failed_checks": []}
        }))
        with patch("shutil.which", return_value="scanner"), patch("builtins.print"):
            for tfsec, checkov, status in [(clean, ok, 0), (broken, ok, 1), (clean, broken, 1)]:
                with patch("subprocess.run", side_effect=[None, tfsec, clean, checkov]):
                    self.assertEqual(gate["main"](), status)


if __name__ == "__main__":
    unittest.main()

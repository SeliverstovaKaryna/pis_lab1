from pathlib import Path
import unittest


PROJECT_ROOT = Path(__file__).resolve().parents[1]
OPENAPI_PATH = PROJECT_ROOT / "spec" / "openapi.yaml"


def read_top_level_mapping_block(block_name):
    lines = OPENAPI_PATH.read_text(encoding="utf-8").splitlines()
    block_start = None

    for index, line in enumerate(lines):
        if line == f"{block_name}:":
            block_start = index + 1
            break

    if block_start is None:
        return None

    values = {}
    for line in lines[block_start:]:
        if line and not line.startswith(" "):
            break
        stripped = line.strip()
        if not stripped or stripped.startswith("- ") or ":" not in stripped:
            continue
        key, value = stripped.split(":", 1)
        values[key] = value.strip().strip("'\"")
    return values


class OpenApiContractTest(unittest.TestCase):
    def test_api_gate_decision_is_go(self):
        api_gate = read_top_level_mapping_block("x-api-gate")

        self.assertIsNotNone(api_gate, "OpenAPI contract must contain top-level x-api-gate.")
        self.assertEqual(api_gate["gate"], "API-GATE")
        self.assertEqual(api_gate["decision"], "GO")


if __name__ == "__main__":
    unittest.main()

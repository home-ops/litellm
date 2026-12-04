import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


REPO_ROOT = Path(__file__).resolve().parents[1]
PATCHER = REPO_ROOT / "scripts" / "patch_litellm.py"
SOURCE_FILES = (
    Path("litellm_core_utils/get_litellm_params.py"),
    Path("main.py"),
)
SOURCE_SNIPPETS = (
    '            "github_copilot_auth_type",\n'
    '            "github_copilot_host",\n',
    '                    "github_copilot_auth_type",\n'
    '                    "github_copilot_host",\n',
)


class PatchLiteLLMTests(unittest.TestCase):
    def make_source_tree(self, root: Path) -> tuple[Path, Path]:
        targets = (
            root / SOURCE_FILES[0],
            root / SOURCE_FILES[1],
        )
        for target, content in zip(targets, SOURCE_SNIPPETS, strict=True):
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(content, encoding="utf-8")
        return targets

    def run_patcher(self, root: Path) -> subprocess.CompletedProcess[str]:
        try:
            return subprocess.run(
                [sys.executable, str(PATCHER), "--root", str(root)],
                capture_output=True,
                check=False,
                text=True,
            )
        except FileNotFoundError as error:
            return subprocess.CompletedProcess([], 127, "", str(error))

    def test_patch_forwards_credential_name_through_both_bridge_allowlists(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            targets = self.make_source_tree(Path(temporary_directory))

            result = self.run_patcher(Path(temporary_directory))

            self.assertEqual(result.returncode, 0, result.stderr)
            for target, snippet in zip(targets, SOURCE_SNIPPETS, strict=True):
                expected = snippet.replace(
                    '            "github_copilot_host",\n',
                    '            "litellm_credential_name",\n'
                    '            "github_copilot_host",\n',
                )
                if target.name == "main.py":
                    expected = snippet.replace(
                        '                    "github_copilot_host",\n',
                        '                    "litellm_credential_name",\n'
                        '                    "github_copilot_host",\n',
                    )
                self.assertEqual(target.read_text(encoding="utf-8"), expected)

    def test_patch_is_idempotent(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            targets = self.make_source_tree(root)

            first = self.run_patcher(root)
            first_contents = tuple(target.read_text(encoding="utf-8") for target in targets)
            second = self.run_patcher(root)

            self.assertEqual(first.returncode, 0, first.stderr)
            self.assertEqual(second.returncode, 0, second.stderr)
            self.assertEqual(
                tuple(target.read_text(encoding="utf-8") for target in targets),
                first_contents,
            )

    def test_unrecognized_source_fails_without_partial_patch(self) -> None:
        with tempfile.TemporaryDirectory() as temporary_directory:
            root = Path(temporary_directory)
            targets = self.make_source_tree(root)
            original = tuple(target.read_text(encoding="utf-8") for target in targets)
            targets[1].write_text("unexpected upstream source\n", encoding="utf-8")
            original_second = targets[1].read_text(encoding="utf-8")

            result = self.run_patcher(root)

            self.assertNotEqual(result.returncode, 0)
            self.assertEqual(targets[0].read_text(encoding="utf-8"), original[0])
            self.assertEqual(targets[1].read_text(encoding="utf-8"), original_second)


if __name__ == "__main__":
    unittest.main()

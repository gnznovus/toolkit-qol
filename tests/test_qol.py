import unittest
import io
from pathlib import Path
from unittest import mock
import shutil
import uuid
from contextlib import redirect_stdout, redirect_stderr

from qol import __version__, abspath, csv_slicer, files, get_logger, retry, smart_sleep
from qol.cli import main as cli_main


class TestQol(unittest.TestCase):
    def make_temp_dir(self) -> Path:
        temp_dir = Path(__file__).parent / ".tmp" / uuid.uuid4().hex
        temp_dir.mkdir(parents=True, exist_ok=True)
        self.addCleanup(lambda: shutil.rmtree(temp_dir, ignore_errors=True))
        return temp_dir

    def test_abspath_resolves_relative_to_caller_file(self):
        resolved = Path(abspath("fixtures"))
        self.assertTrue(resolved.is_absolute())
        self.assertEqual(resolved.name, "fixtures")
        self.assertEqual(resolved.parent.name, "tests")

    def test_files_can_write_and_read_text(self):
        tmp_dir = self.make_temp_dir()
        files(tmp_dir, "note.txt", mode="w", content="hello")
        self.assertEqual(files(tmp_dir, "note.txt", mode="r"), "hello")
        self.assertEqual(files(tmp_dir, mode="ls"), ["note.txt"])

    def test_files_can_write_and_read_json(self):
        tmp_dir = self.make_temp_dir()
        payload = {"name": "qol", "kind": "toolkit"}
        files(tmp_dir, "data.json", mode="w", content=payload)
        self.assertEqual(files(tmp_dir, "data.json", mode="r"), payload)

    def test_files_can_append_csv_rows(self):
        tmp_dir = self.make_temp_dir()
        files(tmp_dir, "data.csv", mode="w", content=[["a", "b"]])
        files(tmp_dir, "data.csv", mode="a", content=[["c", "d"]])
        self.assertEqual(files(tmp_dir, "data.csv", mode="r"), [["a", "b"], ["c", "d"]])

    def test_files_reject_invalid_mode(self):
        tmp_dir = self.make_temp_dir()
        with self.assertRaises(ValueError):
            files(tmp_dir, "note.txt", mode="boom")

    def test_files_missing_file_with_ensure_exists_false_returns_none(self):
        tmp_dir = self.make_temp_dir()
        self.assertIsNone(files(tmp_dir, "missing.txt", mode="r", ensure_exists=False))

    def test_files_reject_json_append(self):
        tmp_dir = self.make_temp_dir()
        files(tmp_dir, "data.json", mode="w", content={"name": "qol"})
        with self.assertRaises(ValueError):
            files(tmp_dir, "data.json", mode="a", content={"name": "again"})

    def test_files_reject_invalid_csv_payload(self):
        tmp_dir = self.make_temp_dir()
        with self.assertRaises(ValueError):
            files(tmp_dir, "data.csv", mode="w", content={"not": "rows"})

    def test_csv_slicer_respects_row_and_column_indexing(self):
        data = [["r1c1", "r1c2", "r1c3"], ["r2c1", "r2c2", "r2c3"]]
        self.assertEqual(csv_slicer(data, rows=[1], cols=[1, 3]), [["r2c1", "r2c3"]])

    def test_get_logger_creates_file_handler(self):
        tmp_dir = self.make_temp_dir()
        logger = get_logger("qol-test", stream=False, log_dir=tmp_dir)
        logger.info("hello")

        log_file = Path(tmp_dir) / "qol-test.log"
        self.assertTrue(log_file.exists())
        self.assertIn("hello", log_file.read_text(encoding="utf-8"))

    def test_get_logger_reconfigures_same_logger_name(self):
        first_dir = self.make_temp_dir()
        second_dir = self.make_temp_dir()

        logger = get_logger("qol-reconfig", stream=False, log_dir=first_dir)
        logger.info("first")

        logger = get_logger("qol-reconfig", stream=False, log_dir=second_dir)
        logger.info("second")

        first_log = first_dir / "qol-reconfig.log"
        second_log = second_dir / "qol-reconfig.log"

        self.assertTrue(first_log.exists())
        self.assertTrue(second_log.exists())
        self.assertIn("first", first_log.read_text(encoding="utf-8"))
        self.assertNotIn("second", first_log.read_text(encoding="utf-8"))
        self.assertIn("second", second_log.read_text(encoding="utf-8"))

    def test_retry_retries_until_success(self):
        attempts = {"count": 0}

        @retry(retries=3, delay=0, jitter=0)
        def flaky():
            attempts["count"] += 1
            if attempts["count"] < 3:
                raise ValueError("try again")
            return "ok"

        self.assertEqual(flaky(), "ok")
        self.assertEqual(attempts["count"], 3)

    def test_retry_rejects_invalid_arguments(self):
        with self.assertRaises(ValueError):
            retry(retries=0)
        with self.assertRaises(ValueError):
            retry(delay=-1)
        with self.assertRaises(ValueError):
            retry(backoff=0.5)
        with self.assertRaises(ValueError):
            retry(jitter=-0.1)

    def test_smart_sleep_returns_wait_time(self):
        with mock.patch("qol.smart_sleep.time.sleep") as sleep_mock:
            wait = smart_sleep(0.1, 0.1)
            self.assertEqual(wait, 0.1)
            sleep_mock.assert_called_once_with(0.1)

    def test_smart_sleep_rejects_negative_values(self):
        with self.assertRaises(ValueError):
            smart_sleep(-0.1, 0.5)
        with self.assertRaises(ValueError):
            smart_sleep(0.1, -0.5)

    def test_cli_help_prints_usage(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = cli_main([])
        self.assertEqual(exit_code, 0)
        self.assertIn("usage:", stdout.getvalue())
        self.assertIn("init", stdout.getvalue())

    def test_cli_version_prints_current_version(self):
        stdout = io.StringIO()
        with redirect_stdout(stdout):
            with self.assertRaises(SystemExit) as exc:
                cli_main(["--version"])
        self.assertEqual(exc.exception.code, 0)
        self.assertIn(__version__, stdout.getvalue())

    def test_cli_init_creates_expected_structure(self):
        parent_dir = self.make_temp_dir()
        project_dir = parent_dir / "demo_project"

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = cli_main(["init", str(project_dir)])

        self.assertEqual(exit_code, 0)
        self.assertTrue((project_dir / "src").is_dir())
        self.assertTrue((project_dir / "storage").is_dir())
        self.assertTrue((project_dir / "utility").is_dir())
        self.assertTrue((project_dir / ".env").is_file())
        self.assertTrue((project_dir / "config.py").is_file())
        self.assertTrue((project_dir / "main.py").is_file())
        self.assertTrue((project_dir / "README.md").is_file())
        self.assertTrue((project_dir / "requirements.txt").is_file())
        self.assertIn("Created project scaffold", stdout.getvalue())

    def test_cli_init_can_add_optional_tests_and_env_example(self):
        parent_dir = self.make_temp_dir()
        project_dir = parent_dir / "extended_project"

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = cli_main(["init", str(project_dir), "--tests", "--env-example"])

        self.assertEqual(exit_code, 0)
        self.assertTrue((project_dir / "tests").is_dir())
        self.assertTrue((project_dir / ".env.example").is_file())
        self.assertIn("tests/", stdout.getvalue())
        self.assertIn(".env.example", stdout.getvalue())

    def test_cli_init_rejects_non_empty_directory(self):
        project_dir = self.make_temp_dir()
        (project_dir / "existing.txt").write_text("already here", encoding="utf-8")

        stderr = io.StringIO()
        with redirect_stderr(stderr):
            with self.assertRaises(SystemExit) as exc:
                cli_main(["init", str(project_dir)])

        self.assertEqual(exc.exception.code, 1)
        self.assertIn("not empty", stderr.getvalue())

    @mock.patch("qol.bootstrap.subprocess.run")
    def test_cli_init_with_git_runs_git_init(self, subprocess_run_mock):
        parent_dir = self.make_temp_dir()
        project_dir = parent_dir / "git_project"

        stdout = io.StringIO()
        with redirect_stdout(stdout):
            exit_code = cli_main(["init", str(project_dir), "--git"])

        self.assertEqual(exit_code, 0)
        subprocess_run_mock.assert_called_once()
        args, kwargs = subprocess_run_mock.call_args
        self.assertEqual(args[0], ["git", "init"])
        self.assertEqual(Path(kwargs["cwd"]), project_dir.resolve())
        self.assertIn(".git/", stdout.getvalue())


if __name__ == "__main__":
    unittest.main()

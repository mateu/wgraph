import importlib.util
import tempfile
import unittest
from pathlib import Path
from unittest import mock


def load_module():
    module_path = Path(__file__).resolve().parent.parent / "load-bundle.py"
    spec = importlib.util.spec_from_file_location("load_bundle", module_path)
    module = importlib.util.module_from_spec(spec)
    assert spec is not None
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class LoadBundleTests(unittest.TestCase):
    def test_run_select_wraps_request_exception(self) -> None:
        module = load_module()

        with mock.patch.object(
            module.requests,
            "post",
            side_effect=module.RequestException("timeout"),
        ):
            with self.assertRaises(RuntimeError) as ctx:
                module.run_select("http://example/sparql", "SELECT * WHERE {}")

        self.assertIn("SPARQL query request failed", str(ctx.exception))

    def test_main_returns_nonzero_when_put_raises(self) -> None:
        module = load_module()

        with tempfile.TemporaryDirectory() as tmpdir:
            bundle = Path(tmpdir) / "bundle.nt"
            bundle.write_text("<s> <p> <o> .\n", encoding="utf-8")

            with mock.patch.object(module, "get_total_triples", return_value=None):
                with mock.patch.object(
                    module.requests,
                    "put",
                    side_effect=module.RequestException("connection refused"),
                ):
                    with mock.patch.object(module, "get_class_counts", return_value={}):
                        with mock.patch.object(module, "parse_args") as parse_args_mock:
                            parse_args_mock.return_value = mock.Mock(
                                bundle=str(bundle),
                                dataset_base="http://example/ds",
                            )
                            status = module.main()

        self.assertEqual(status, 1)


if __name__ == "__main__":
    unittest.main()

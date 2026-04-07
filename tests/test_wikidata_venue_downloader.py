import tempfile
import unittest
from pathlib import Path
from unittest import mock

import requests

from entity_registry import ENTITY_CLASSES
from wikidata_venue_downloader import download_query_to_ttl, download_entity


class DownloadQueryToTtlTests(unittest.TestCase):
    def test_retries_after_http_failure_then_succeeds(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "venues.ttl"

            first = mock.Mock(status_code=503, text="service unavailable")
            second = mock.Mock(status_code=200, text="@prefix wd: <http://www.wikidata.org/entity/> .")

            with mock.patch("wikidata_venue_downloader.requests.get", side_effect=[first, second]) as get_mock:
                with mock.patch("wikidata_venue_downloader.time.sleep") as sleep_mock:
                    status = download_query_to_ttl(
                        "CONSTRUCT {} WHERE {}",
                        str(out_path),
                        "theater",
                        retries=1,
                        retry_delay_seconds=0.5,
                    )

            self.assertEqual(status, 200)
            self.assertTrue(out_path.exists())
            self.assertEqual(get_mock.call_count, 2)
            sleep_mock.assert_called_once_with(0.5)

    def test_returns_zero_when_request_exception_exhausts_retries(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            out_path = Path(tmpdir) / "venues.ttl"

            with mock.patch(
                "wikidata_venue_downloader.requests.get",
                side_effect=requests.RequestException("boom"),
            ) as get_mock:
                with mock.patch("wikidata_venue_downloader.time.sleep") as sleep_mock:
                    status = download_query_to_ttl(
                        "CONSTRUCT {} WHERE {}",
                        str(out_path),
                        "museum",
                        retries=2,
                        retry_delay_seconds=0.25,
                    )

            self.assertEqual(status, 0)
            self.assertFalse(out_path.exists())
            self.assertEqual(get_mock.call_count, 3)
            self.assertEqual(sleep_mock.call_count, 2)


class DownloadEntityTests(unittest.TestCase):
    def test_download_entity_forwards_retry_parameters(self) -> None:
        entity = ENTITY_CLASSES["castles"]

        with mock.patch("wikidata_venue_downloader.download_query_to_ttl", return_value=200) as call_mock:
            status = download_entity(entity, retries=4, retry_delay_seconds=2.0)

        self.assertEqual(status, 200)
        call_mock.assert_called_once()
        _, kwargs = call_mock.call_args
        self.assertEqual(kwargs["retries"], 4)
        self.assertEqual(kwargs["retry_delay_seconds"], 2.0)


if __name__ == "__main__":
    unittest.main()

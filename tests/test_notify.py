import json
import os
import tempfile
import unittest
from unittest import mock

import monitor
import notify


class DigestTests(unittest.TestCase):
    def test_alerts_are_collected_then_grouped_by_store(self):
        with tempfile.TemporaryDirectory() as folder:
            path = os.path.join(folder, "digest-x.jsonl")
            for store, content in (("Sierra", "boots"), ("Uniqlo", "shirt\npants"), ("Sierra", "socks")):
                with mock.patch.object(monitor, "NOTIFY_DIGEST_FILE", path), \
                        mock.patch.object(monitor, "NOTIFY_STORE", store), \
                        mock.patch.object(monitor, "send_discord_message") as discord:
                    monitor.send_notification(content)
                    discord.assert_not_called()
            self.assertEqual(
                notify.build_lines([path]),
                ["**Uniqlo**", "shirt", "pants", "", "**Sierra**", "boots", "socks"],
            )

    def test_empty_run_has_no_lines(self):
        self.assertEqual(notify.build_lines([]), [])

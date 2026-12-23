import contextlib
import hashlib
import io
import json
from pathlib import Path
import subprocess
import tempfile
import unittest
from unittest.mock import patch

import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "skills" / "toss-front-check" / "scripts"))
import front

USB = "List of devices attached\nPRIVATE_ID device usb:1-2 transport_id:3\n"


class FrontTests(unittest.TestCase):
    def test_samples_and_no_usb(self):
        with patch("front.inspect", side_effect=AssertionError):
            buf = io.StringIO()
            with contextlib.redirect_stdout(buf):
                self.assertEqual(front.main(["demo", "--json"]), 0)
        obj = json.loads(buf.getvalue())
        self.assertEqual(obj["source"], "demo")
        self.assertEqual(obj["status"], "BASELINE_ONLY")
        self.assertFalse(obj["write_authorized"])

    def test_target(self):
        values = list(front.SAMPLE)
        values[1] = "Toss Front"
        values[4:10] = ["13", "33", "20", front.TARGET, "encrypted", "file"]
        self.assertEqual(front.classify(values)[0], "TARGET_PRESENT")
        values[7] = "other"
        self.assertEqual(front.classify(values)[0], "REVIEW")

    def test_unknowns(self):
        for idx in (0, 1, 2, 3, 4, 5, 6, 8, 10, 11, 12, 13):
            changed = list(front.SAMPLE)
            changed[idx] = "different"
            self.assertEqual(front.classify(changed)[0], "REVIEW")
        with self.assertRaises(front.Stop):
            front.classify([])

    def test_reject_non_usb_or_multiple(self):
        for listing in ("", USB + "another device usb:2 transport_id:4",
                        "one device transport_id:2", "one offline usb:4 transport_id:2",
                        "one unauthorized usb:1 transport_id:1",
                        "one device usb:4 transport_id:2_bad"):
            with self.subTest(listing=listing), self.assertRaises(front.Stop):
                front.transport(listing)

    def test_transport_is_pinned_and_output_is_redacted(self):
        calls = []
        def fake(args, **kw):
            self.assertEqual(args[:5], ["adb", "-H", "127.0.0.1", "-P", "5041"])
            self.assertNotIn("ADB_SERVER_SOCKET", kw["env"])
            op = args[5:]
            calls.append(op)
            if op == ["devices", "-l"]:
                reply = USB
            else:
                self.assertEqual(op[:4], ["-t", "3", "shell", "getprop"])
                self.assertIn(op[4], front.FIELDS)
                reply = "PRIVATE_VALUE"
            return subprocess.CompletedProcess(args, 0, stdout=reply.encode())
        with patch.dict("os.environ", {"ADB_SERVER_SOCKET": "deliberately_unset"}):
            result = front.inspect(5041, run=fake)
        self.assertEqual(result[0], "REVIEW")
        self.assertNotIn("PRIVATE", str(result))
        self.assertEqual(len(calls), len(front.FIELDS) + 2)

    def test_reconnect(self):
        devices = iter([USB, USB.replace("transport_id:3", "transport_id:4")])
        def fake(args, **kw):
            out = next(devices) if args[-1] == "-l" else ""
            return subprocess.CompletedProcess(args, 0, stdout=out.encode())
        with self.assertRaisesRegex(front.Stop, "USB_REQUIRED"):
            front.inspect(5037, run=fake)

    def test_redact_exceptions(self):
        def fake(*args, **kwargs):
            raise subprocess.TimeoutExpired("PRIVATE_ID", 5)
        with self.assertRaisesRegex(front.Stop, "^ADB_FAILED$"):
            front.inspect(5037, run=fake)

    def test_hash_and_fail_closed(self):
        body = b"mock"
        digest = hashlib.sha256(body).hexdigest()
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
                front.IMAGES, {k: (4, digest) for k in front.IMAGES}):
            root = Path(tmp)
            self.assertEqual(front.verify(root)[0], "REVIEW")
            for name in front.IMAGES:
                (root / name).write_bytes(body)
            self.assertEqual(front.verify(root)[0], "FILES_MATCH")
            (root / "boot.img").write_bytes(b"MOCK")
            self.assertEqual(front.verify(root)[0], "REVIEW")
            (root / "boot.img").write_bytes(body)
            (root / (front.TARGET + ".zip")).write_bytes(body)
            self.assertEqual(front.verify(root)[0], "REVIEW")

    def test_invalid_port(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(front.main(["inspect", "--port", "0"]), 2)


if __name__ == "__main__":
    unittest.main()

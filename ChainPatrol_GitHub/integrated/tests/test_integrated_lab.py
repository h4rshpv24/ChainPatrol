"""Offline unit tests; no sockets or external systems."""
import unittest
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from integrated_lab import block_payloads, authenticated_bytes, check_block, decode_interval, FLOW_ID
from trailer import create_trailer
from binary_utils import bytes_to_bits
from verification import BlockVerifier


class LabTests(unittest.TestCase):
    def setUp(self):
        self.payload = block_payloads(1)
        self.verifier = BlockVerifier(FLOW_ID)
        self.bits = list(bytes_to_bits(create_trailer(1, FLOW_ID, authenticated_bytes(self.payload))))

    def test_timing_bands(self):
        self.assertEqual(decode_interval(80), "0")
        self.assertEqual(decode_interval(120), "1")
        self.assertIsNone(decode_interval(100))
        self.assertIsNone(decode_interval(140))

    def test_valid(self):
        self.assertEqual(check_block(self.verifier, "watermark", self.payload, self.bits)["state"], "RECOVERED")
        self.assertEqual(self.verifier.tracker.expected_block, 2)

    def test_modified_payload(self):
        altered = self.payload.copy()
        altered[9] = b"Fixed changed sample"
        self.assertEqual(check_block(self.verifier, "watermark", altered, self.bits)["state"], "ATTACKED")
        self.assertEqual(self.verifier.tracker.expected_block, 1)

    def test_timing_uncertain(self):
        bits = self.bits.copy()
        bits[9] = None
        self.assertEqual(check_block(self.verifier, "watermark", self.payload, bits)["state"], "UNDECODABLE")
        self.assertEqual(self.verifier.tracker.expected_block, 1)

    def test_wrong_flow(self):
        bits = list(bytes_to_bits(create_trailer(1, 6, authenticated_bytes(self.payload))))
        self.assertEqual(check_block(self.verifier, "watermark", self.payload, bits)["state"], "ATTACKED")

    def test_wrong_sequence(self):
        bits = list(bytes_to_bits(create_trailer(2, FLOW_ID, authenticated_bytes(self.payload))))
        self.assertEqual(check_block(self.verifier, "watermark", self.payload, bits)["state"], "ATTACKED")

    def test_incomplete_block(self):
        self.assertEqual(check_block(self.verifier, "watermark", self.payload[:-1], self.bits[:-1])["state"], "ATTACKED")

    def test_normal(self):
        self.assertEqual(check_block(self.verifier, "normal", self.payload, [])["state"], "NORMAL")


if __name__ == "__main__":
    unittest.main(verbosity=2)

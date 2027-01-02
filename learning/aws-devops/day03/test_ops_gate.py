import io
import json
import unittest
from ops_gate import analyze, parse_line


def event(code=200, latency=100, stamp="2027-01-02T06:00:00Z"):
    return json.dumps({"timestamp": stamp, "status": code, "latency_ms": latency}) + "\n"


class GateTests(unittest.TestCase):
    def test_healthy(self):
        report, code = analyze([event()] * 20)
        self.assertEqual((report["gate"], code, report["error_pct"], report["p95_latency_ms"]), ("PASS", 0, 0.0, 100.0))

    def test_degraded_errors_and_latency(self):
        report, code = analyze([event()] * 18 + [event(503, 900), event(500, 1100)])
        self.assertEqual((code, report["error_pct"], report["p95_latency_ms"]), (1, 10.0, 900.0))

    def test_exact_error_threshold_blocks(self):
        self.assertEqual(analyze([event()] * 19 + [event(503)])[1], 1)

    def test_exact_latency_limit_passes(self):
        self.assertEqual(analyze([event(200, 500)] * 20)[1], 0)

    def test_json_error_blocks(self):
        report, code = analyze([event()] * 20 + ["{broken"])
        self.assertEqual((code, report["invalid_count"]), (2, 1))

    def test_insufficient_samples(self):
        self.assertEqual(analyze([])[1], 2)
        self.assertEqual(analyze([event()] * 19)[1], 2)

    def test_invalid_status_latency(self):
        for code, latency in [(True, 1), (200, -1), (200, float("nan")), (600, 1), (200, True)]:
            with self.subTest(code=code, latency=latency):
                self.assertEqual(analyze([event(code, latency)] * 20)[1], 2)

    def test_time_zone_required_and_normalized(self):
        self.assertEqual(analyze([event(stamp="2027-01-02T06:00:00")] * 20)[1], 2)
        dt, _, _ = parse_line(event(stamp="2027-01-02T15:00:00+09:00"))
        self.assertEqual(dt.isoformat(), "2027-01-02T06:00:00+00:00")


if __name__ == "__main__":
    unittest.main()

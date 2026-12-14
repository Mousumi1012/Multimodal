import unittest

from stats import percentile


class PercentileTests(unittest.TestCase):
    def test_interpolated_percentiles(self):
        values = [0.0, 10.0, 20.0, 30.0, 40.0]
        self.assertEqual(percentile(values, 0.50), 20.0)
        self.assertAlmostEqual(percentile(values, 0.95), 38.0)

    def test_empty_values_have_no_percentile(self):
        self.assertIsNone(percentile([], 0.95))


if __name__ == "__main__":
    unittest.main()

"""Regression tests for tapered Fourier transform windows."""

import unittest

import numpy as np

import sys; sys.path.append('../..')  # analysis:ignore
from parseq.utils.ft import make_ft_window


class TestFTWindow(unittest.TestCase):
    def test_unsampled_tapers(self):
        x = np.arange(7, dtype=float)
        for kind in ('linear-tapered', 'cosine-tapered', 'Gaussian-tapered'):
            for vmin in (0., 0.25):
                with self.subTest(kind=kind, vmin=vmin):
                    window = make_ft_window(kind, x, 1.25, 4.75, 0.5, vmin)
                    np.testing.assert_allclose(
                        window, [vmin, vmin, 1, 1, 1, vmin, vmin])

    def test_only_right_taper_sampled(self):
        x = np.arange(7, dtype=float)
        for kind in ('linear-tapered', 'cosine-tapered'):
            with self.subTest(kind=kind):
                window = make_ft_window(kind, x, 1.25, 5.25, 0.5, 0.2)
                np.testing.assert_allclose(
                    window, [0.2, 0.2, 1, 1, 1, 0.6, 0.2])


if __name__ == '__main__':
    unittest.main()

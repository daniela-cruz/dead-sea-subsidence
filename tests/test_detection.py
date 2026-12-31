
"""
Unit tests for pixel-based spatial detection.

These tests verify classification accuracy, detection
metrics, missing-data handling and boundary conditions
using small synthetic arrays with known expected results.

Tests are organized using the Arrange-Act-Assert pattern.
"""

import unittest
import numpy as np

from detection import (
    classify_detection,
    calculate_detection_metrics
)


class TestDetection(unittest.TestCase):
    """Verify spatial detection and evaluation logic."""

    def test_pixel_classification(self):
        """
        Verify all five classification categories.

        Invalid measurements must remain NoData even
        when located inside a reference region.
        """

        # Arrange
        filtered = np.array([
            [-10.0, -10.0, -2.0],
            [-2.0, np.nan, -2.0]
        ])

        inside = np.array([
            [True, False, True],
            [False, True, False]
        ])

        valid = np.isfinite(filtered)

        # Expected classes:
        # TP, FP, FN
        # TN, NoData, TN
        expected = np.array([
            [1, 2, 3],
            [0, 4, 0]
        ], dtype=np.uint8)

        # Act
        result = classify_detection(
            filtered,
            inside,
            valid,
            threshold=-5.0
        )

        # Assert
        np.testing.assert_array_equal(
            result,
            expected
        )

        self.assertEqual(result.dtype, np.uint8)

    def test_detection_metrics(self):
        """
        Verify pixel counts and the IoU calculation.

        True negatives and NoData pixels must not
        contribute to the IoU denominator.
        """

        # Arrange
        classification = np.array([
            [1, 2, 3],
            [0, 4, 0]
        ], dtype=np.uint8)

        # Act
        metrics = calculate_detection_metrics(
            classification
        )

        # Assert
        self.assertEqual(metrics["tp"], 1)
        self.assertEqual(metrics["fp"], 1)
        self.assertEqual(metrics["fn"], 1)
        self.assertEqual(metrics["tn"], 2)
        self.assertEqual(metrics["nodata"], 1)

        # IoU = TP / (TP + FP + FN) = 1 / 3.
        self.assertAlmostEqual(
            metrics["iou"],
            1 / 3
        )

    def test_empty_union(self):
        """
        Verify handling of an undefined IoU.

        When neither detected nor reference pixels
        exist, the union is empty and IoU must be NaN.
        """

        # Arrange
        classification = np.array([
            [0, 0],
            [0, 4]
        ], dtype=np.uint8)

        # Act
        metrics = calculate_detection_metrics(
            classification
        )

        # Assert
        self.assertTrue(np.isnan(metrics["iou"]))

    def test_threshold_boundary(self):
        """
        Verify the strict detection threshold.

        A displacement equal to the threshold must
        not be classified as detected.
        """

        # Arrange
        filtered = np.array([
            [-5.01, -5.0, -4.99]
        ])

        inside = np.array([
            [True, True, True]
        ])

        valid = np.isfinite(filtered)

        expected = np.array([
            [1, 3, 3]
        ], dtype=np.uint8)

        # Act
        result = classify_detection(
            filtered,
            inside,
            valid,
            threshold=-5.0
        )

        # Assert
        np.testing.assert_array_equal(
            result,
            expected
        )

    def test_mismatched_shapes(self):
        """
        Verify rejection of incompatible raster dimensions.

        Displacement and mask arrays must represent
        the same spatial grid.
        """

        # Arrange
        filtered = np.zeros((2, 3))
        inside = np.ones((2, 2), dtype=bool)
        valid = np.isfinite(filtered)

        # Act and Assert
        with self.assertRaises(ValueError):
            classify_detection(
                filtered,
                inside,
                valid,
                threshold=-5.0
            )


if __name__ == "__main__":
    unittest.main()

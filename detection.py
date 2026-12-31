
"""
Pixel-based spatial detection and evaluation.

This module classifies deformation detections relative to
predefined spatial reference regions and calculates the
Intersection over Union (IoU) metric.

Reference regions are treated as spatial evaluation targets,
not necessarily as exact physical deformation boundaries.

Missing or invalid measurements are excluded from the
detection evaluation.
"""

import numpy as np


# Mutually exclusive pixel classification codes.
TRUE_NEGATIVE = 0
TRUE_POSITIVE = 1
FALSE_POSITIVE = 2
FALSE_NEGATIVE = 3
NO_DATA = 4


def classify_detection(filtered, inside, valid, threshold):
    """
    Classify pixels relative to spatial reference regions.

    Parameters
    ----------
    filtered : numpy.ndarray
        Filtered LOS displacement field in millimeters.

    inside : numpy.ndarray
        Boolean mask identifying pixels inside the
        reference regions.

    valid : numpy.ndarray
        Boolean mask identifying valid measurements.

    threshold : float
        Detection threshold in millimeters.
        Displacements below this value are detected.

    Returns
    -------
    numpy.ndarray
        Classification raster containing integer codes
        for TP, FP, FN, TN and NoData pixels.
    """

    if not (
        filtered.shape == inside.shape == valid.shape
    ):
        raise ValueError(
            "Input arrays must have identical shapes."
        )

    # A: valid pixels detected by the threshold criterion.
    detected = valid & (filtered < threshold)

    # B: valid pixels inside the spatial reference regions.
    reference = valid & inside

    # Only five integer classes are required.
    # uint8 uses one byte per pixel, compared with eight
    # bytes for float64, reducing raster memory usage.
    #
    # Initialize all pixels as NoData so that invalid
    # measurements remain excluded from classification.
    classification = np.full(
        filtered.shape,
        NO_DATA,
        dtype=np.uint8
    )

    # Vectorized Boolean masking classifies entire arrays
    # without explicit Python loops over individual pixels.
    # This reduces Python-level overhead and is particularly
    # useful when processing large geospatial rasters.

    # Valid pixels outside both detected and reference areas.
    classification[
        valid & ~detected & ~reference
    ] = TRUE_NEGATIVE

    # Intersection of detected and reference areas.
    classification[
        detected & reference
    ] = TRUE_POSITIVE

    # Detected pixels outside the reference regions.
    classification[
        detected & ~reference
    ] = FALSE_POSITIVE

    # Reference pixels missed by the detection criterion.
    classification[
        reference & ~detected
    ] = FALSE_NEGATIVE

    return classification


def calculate_detection_metrics(classification):
    """
    Calculate pixel counts and spatial detection metrics.

    Parameters
    ----------
    classification : numpy.ndarray
        Raster containing the defined classification codes.

    Returns
    -------
    dict
        Pixel counts for all five classes and the IoU score.
        IoU is NaN when the union of the detected and
        reference regions is empty.
    """

    tp = int(np.count_nonzero(
        classification == TRUE_POSITIVE
    ))

    fp = int(np.count_nonzero(
        classification == FALSE_POSITIVE
    ))

    fn = int(np.count_nonzero(
        classification == FALSE_NEGATIVE
    ))

    tn = int(np.count_nonzero(
        classification == TRUE_NEGATIVE
    ))

    nodata = int(np.count_nonzero(
        classification == NO_DATA
    ))

    # IoU = intersection / union = TP / (TP + FP + FN).
    #
    # True negatives are excluded so that large background
    # regions do not artificially inflate the overlap score.
    # NoData pixels are also excluded from the evaluation.
    union = tp + fp + fn

    # An empty union makes IoU mathematically undefined.
    iou = tp / union if union else np.nan

    return {
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "tn": tn,
        "nodata": nodata,
        "iou": iou
    }

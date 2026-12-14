
import numpy as np
from scipy.ndimage import gaussian_filter


def gaussian_denoise(data, sigma=1.0):

    data = np.ma.asarray(data, dtype=float)
    data = data.filled(np.nan)

    valid = np.isfinite(data)
    values = np.where(valid, data, 0.0)

    numerator = gaussian_filter(
        values, sigma=sigma
    )

    denominator = gaussian_filter(
        valid.astype(float), sigma=sigma
    )

    filtered = np.full(data.shape, np.nan)

    np.divide(
        numerator,
        denominator,
        out=filtered,
        where=denominator > 0.1
    )

    filtered[~valid] = np.nan

    return filtered


# Scientific Model and Numerical Methods

## 1. Scientific Scope

This project investigates numerical methods for the downstream analysis of synthetic satellite line-of-sight (LOS) displacement measurements.

The computational experiments are inspired by InSAR based ground deformation research along the Dead Sea coastline.

The objective is to investigate the behavior and limitations of geospatial analysis, spatial filtering, deformation detection, and temporal regression under controlled synthetic conditions.

The application does not simulate radar wave propagation, interferogram formation, or the complete InSAR measurement process.

## 2. Synthetic Spatial Deformation Model

Implementation: `spatial_experiment.py`, `generate_fields()`.

### 2.1 Spatial Domain

The experiment uses a two-dimensional raster with the following properties:

| Parameter | Value |
| --- | --- |
| Number of rows | 80 |
| Number of columns | 100 |
| Total pixels | 8000 |
| Spatial resolution | 3 x 3 m |
| Spatial extent | 300 x 240 m |
| Coordinate reference system | EPSG:2039 |
| Upper-left easting | 190000 m |
| Upper-left northing | 600000 m |

Each pixel represents a synthetic LOS displacement measurement in millimeters.

For zero-based column and row indices $x$ and $y$, the corresponding pixel-center coordinates are:

$$
E(x)=190000+3(x+0.5)
$$

$$
N(y)=600000-3(y+0.5)
$$

The negative sign in the northing transformation accounts for raster rows increasing downward.

### 2.2 Reference Displacement Field

The synthetic reference field is constructed as the superposition of two isotropic two dimensional Gaussian deformation features:

$$
D(x,y)=\sum_{i=1}^{2} A_i
\exp\left(
-\frac{(x-x_i)^2+(y-y_i)^2}{2s_i^2}
\right)
$$

where:

- $D(x,y)$ is the synthetic LOS displacement.
- $A_i$ is the displacement amplitude.
- $(x_i,y_i)$ is the feature center.
- $s_i$ is the characteristic spatial standard deviation.

The model parameters are:

| Parameter | Large feature | Small feature |
| --- | ---: | ---: |
| Amplitude (mm) | -30 | -25 |
| Center (column, row) | (30, 30) | (67, 53) |
| Standard deviation (pixels) | 6 | 1.5 |
| Standard deviation (m) | 18 | 4.5 |

The different characteristic spatial scales allow the investigation of scale dependent signal attenuation during spatial filtering.

These Gaussian features are phenomenological displacement models rather than solutions of a geomechanical constitutive model.

## 3. Synthetic Measurement Model

Implementation: `spatial_experiment.py`, `generate_fields()`.

### 3.1 Additive Measurement Noise

The initial synthetic measurement field is:

$$
Y(x,y)=D(x,y)+\epsilon(x,y)
$$

The noise samples are independently drawn from a normal distribution:

$$
\epsilon(x,y)\sim\mathcal{N}(0,\sigma_n^2)
$$

where:

$$
\sigma_n=5\ \mathrm{mm}
$$

and therefore:

$$
\sigma_n^2=25\ \mathrm{mm}^2
$$

The random number generator is initialized with seed 42 to support reproducible numerical experiments.

### 3.2 Missing Measurements

Two types of missing observations are introduced:

- Randomly missing pixels with a probability of 0.04.
- A continuous missing-data region covering columns 92 through 99.

Missing measurements are represented using NaN values.

The measurement at the center of the small deformation feature is subsequently assigned a controlled value:

$$
Y(67,53)=D(67,53)+2\ \mathrm{mm}
$$

This deliberate modification ensures that a valid reference measurement is available at the feature center.

Consequently, the final measurement field is not an entirely unmodified realization of the Gaussian noise model.

### 3.3 Validity Mask

A binary validity mask is defined as:

$$
M(x,y)=
\begin{cases}
1, & Y(x,y)\text{ is finite}\\
0, & \text{otherwise}
\end{cases}
$$

The validity mask is used throughout filtering and spatial performance evaluation.

## 4. Normalized Gaussian Filtering

Implementation: `filters.py`, `gaussian_denoise()`.

### 4.1 Gaussian Kernel

The continuous isotropic two-dimensional Gaussian kernel is:

$$
G_{\sigma}(x,y)=
\frac{1}{2\pi\sigma^2}
\exp\left(
-\frac{x^2+y^2}{2\sigma^2}
\right)
$$

where $\sigma$ controls the spatial smoothing scale.

The implementation uses the discrete Gaussian filtering operation provided by `scipy.ndimage.gaussian_filter`.

The smoothing parameter is expressed in pixels.

### 4.2 Missing-Data-Aware Filtering

Direct Gaussian filtering of a raster containing missing observations may propagate invalid values or introduce bias if missing measurements are replaced by zeros without normalization.

A finite valued measurement field is therefore constructed:

$$
V(x,y)=
\begin{cases}
Y(x,y), & M(x,y)=1\\
0, & M(x,y)=0
\end{cases}
$$

Two Gaussian filtering operations are performed:

$$
P_{\sigma}=G_{\sigma}*V
$$

$$
W_{\sigma}=G_{\sigma}*M
$$

where $*$ denotes convolution.

The normalized filtered displacement field is:

$$
\widehat{D}_{\sigma}(x,y)=
\frac{P_{\sigma}(x,y)}
{W_{\sigma}(x,y)}
$$

The division is performed only where:

$$
W_{\sigma}(x,y)>0.1
$$

Pixels that were originally invalid are subsequently restored to NaN.

This procedure reduces the influence of missing observations while preserving the original missing-data mask.

It is a noise reduction method rather than a missing-data reconstruction algorithm.

### 4.3 Unfiltered Baseline

For $\sigma=0$, the filtering operation is bypassed:

$$
\widehat{D}_0=Y
$$

The standard comparison parameters are:

$$
\sigma\in\{0,0.5,1,2,3\}
$$

Additional user selected values can be included in the comparison.

## 5. Analytical Interpretation of Spatial Smoothing

Consider an isolated continuous two dimensional Gaussian feature:

$$
D(r)=A\exp\left(-\frac{r^2}{2s^2}\right)
$$

Convolution with a normalized Gaussian kernel of standard deviation $\sigma$ produces another Gaussian:

$$
D_{\sigma}(r)=
A\frac{s^2}{s^2+\sigma^2}
\exp\left(
-\frac{r^2}{2(s^2+\sigma^2)}
\right)
$$

The resulting characteristic width is:

$$
s_{\mathrm{eff}}=\sqrt{s^2+\sigma^2}
$$

The retained center amplitude fraction is:

$$
\eta=\frac{s^2}{s^2+\sigma^2}
$$

For a fixed smoothing parameter, smaller spatial features experience stronger relative amplitude attenuation.

For example, at $\sigma=2$ pixels:

| Feature | Theoretical retained amplitude |
| --- | ---: |
| Large feature | 90.0% |
| Small feature | 36.0% |

These expressions describe an ideal continuous, noise-free, unbounded domain.

They provide an analytical interpretation of the numerical experiment, but are not used directly by the filtering implementation.

The actual experiment additionally includes discrete sampling, noise, missing observations, and finite raster boundaries.

## 6. Spatial Reference Regions

Implementation: `spatial_experiment.py`, `generate_polygons()`.

Two circular reference regions are generated in the EPSG:2039 coordinate reference system.

| Parameter | Large region | Small region |
| --- | ---: | ---: |
| Center easting (m) | 190100.5 | 190205.5 |
| Center northing (m) | 599908.5 | 599839.5 |
| Radius (m) | 24 | 6 |
| Eastward offset from feature center (m) | 9 | 3 |

The reference regions are deliberately offset from the centers of the corresponding Gaussian deformation features.

This models imperfect spatial reference information.

The vector geometries are converted into a Boolean raster mask using `rasterio.features.geometry_mask`.

The reference polygons are spatial evaluation targets, not exact physical boundaries of the Gaussian displacement field.

## 7. Threshold-Based Spatial Detection

Implementation: `detection.py`, `classify_detection()`.

A pixel is detected when its filtered displacement is below the selected threshold $\tau$.

The detected pixel set is:

$$
A=\{p:M(p)=1,\ \widehat{D}_{\sigma}(p)<\tau\}
$$

The default detection threshold is:

$$
\tau=-5\ \mathrm{mm}
$$

The valid spatial reference set is:

$$
B=\{p:M(p)=1,\ p\text{ is inside a reference region}\}
$$

Let $\Omega_v$ denote the set of originally valid measurement pixels.

Each pixel is assigned to one of five mutually exclusive categories:

| Class | Set definition | Code |
| --- | --- | ---: |
| True positive (TP) | $A\cap B$ | 1 |
| False positive (FP) | $A\setminus B$ | 2 |
| False negative (FN) | $B\setminus A$ | 3 |
| True negative (TN) | $\Omega_v\setminus(A\cup B)$ | 0 |
| NoData | Originally invalid pixels | 4 |

Classification is implemented using vectorized NumPy Boolean operations.

The classification raster uses the `uint8` data type, requiring one byte per pixel.

The classification categories describe agreement with the predefined reference regions rather than verified physical deformation boundaries.

## 8. Quantitative Performance Metrics

### 8.1 Root Mean Square Error

Implementation: `spatial_experiment.py`, `evaluate_filter()`.

Reconstruction error is evaluated at originally valid measurement locations:

$$
\mathrm{RMSE}=
\sqrt{
\frac{1}{N_v}
\sum_{p\in\Omega_v}
\left(
\widehat{D}_{\sigma}(p)-D(p)
\right)^2
}
$$

where $N_v$ is the number of originally valid pixels.

RMSE is expressed in millimeters.

Lower RMSE indicates better global reconstruction of the synthetic reference displacement field.

However, global reconstruction accuracy does not necessarily imply preservation of localized deformation features.

The current implementation assumes finite filtered values at the originally valid locations. If insufficient filter support produces additional NaN values, the calculated RMSE may also become NaN.

### 8.2 Small-Feature Center Displacement

The filtered displacement at the center of the small deformation feature is recorded:

$$
P_{\mathrm{small}}=
\widehat{D}_{\sigma}(67,53)
$$

The reference displacement at this location is approximately -25 mm.

This metric measures local signal preservation and complements the global RMSE metric.

It represents the displacement at a fixed feature center rather than the minimum displacement over the entire raster.

### 8.3 Intersection over Union

Implementation: `detection.py`, `calculate_detection_metrics()`.

Spatial agreement between detected pixels and reference regions is evaluated using Intersection over Union:

$$
\mathrm{IoU}=
\frac{|A\cap B|}{|A\cup B|}
$$

Equivalently:

$$
\mathrm{IoU}=
\frac{TP}{TP+FP+FN}
$$

For a nonempty union:

$$
0\leq\mathrm{IoU}\leq1
$$

True negatives are excluded to prevent large background regions from artificially increasing the overlap score.

Originally invalid measurements are also excluded.

If the union is empty, IoU is undefined and the implementation returns NaN.

### 8.4 Representative Numerical Results

For the default detection threshold of -5 mm:

| Sigma (pixels) | RMSE (mm) | Small center (mm) | IoU |
| ---: | ---: | ---: | ---: |
| 0.0 | 5.013 | -23.000 | 0.123 |
| 0.5 | 3.278 | -22.100 | 0.209 |
| 1.0 | 1.462 | -17.512 | 0.473 |
| 2.0 | 0.903 | -8.695 | 0.480 |
| 3.0 | 0.969 | -4.514 | 0.449 |

The minimum RMSE among the tested parameters occurs at sigma = 2.

However, only approximately 35% of the original small feature displacement amplitude is retained at this smoothing scale.

At sigma = 1, the detection classification produces:

| Category | Pixel count |
| --- | ---: |
| True positive | 196 |
| False positive | 216 |
| False negative | 2 |
| True negative | 6655 |
| NoData | 931 |
| Total | 8000 |

The corresponding IoU is:

$$
\mathrm{IoU}=
\frac{196}{196+216+2}
\approx0.4734
$$

These results demonstrate the trade off between global reconstruction accuracy, local signal preservation, and spatial detection agreement.

![Spatial filtering experiment](screenshots/noise_filtering.png)

## 9. Temporal Displacement Analysis

Implementation: `timeseries.py`.

### 9.1 Measurement Quality Filtering

The temporal input dataset contains synthetic displacement observations associated with measurement dates, site identifiers, and coherence values.

A measurement is retained when:

$$
\gamma_i\geq\gamma_{\min}
$$

and its LOS displacement is finite.

Here, $\gamma_i$ is the supplied coherence value and $\gamma_{\min}$ is the user-selected minimum coherence threshold.

The allowed threshold range is:

$$
0\leq\gamma_{\min}\leq1
$$

The default value is 0.5.

Coherence is used as a measurement quality indicator.

The application does not calculate interferometric coherence from complex SAR observations.

### 9.2 Temporal Coordinate

For each site, the retained observations are sorted chronologically.

Time is expressed in integer days relative to the earliest retained measurement:

$$
t_i=\mathrm{date}_i-\mathrm{date}_{\min}
$$

A site must contain at least three distinct retained measurement dates before regression is performed.

### 9.3 Linear Deformation Model

The temporal displacement model is:

$$
d_i=b+vt_i+e_i
$$

where:

- $d_i$ is the observed LOS displacement in mm.
- $b$ is the regression intercept in mm.
- $v$ is the estimated LOS displacement rate in mm/day.
- $e_i$ is the regression residual.

Ordinary least-squares regression minimizes:

$$
S(b,v)=
\sum_{i=1}^{n}
(d_i-b-vt_i)^2
$$

The estimated displacement rate is:

$$
\widehat{v}=
\frac{
\sum_{i=1}^{n}(t_i-\bar{t})(d_i-\bar{d})
}{
\sum_{i=1}^{n}(t_i-\bar{t})^2
}
$$

The estimated intercept is:

$$
\widehat{b}=\bar{d}-\widehat{v}\bar{t}
$$

The implementation uses `scipy.stats.linregress`.

Coherence is used for measurement selection, not as a regression weight.

### 9.4 Coefficient of Determination

For nonconstant displacement observations:

$$
R^2=
1-
\frac{
\sum_{i=1}^{n}(d_i-\widehat{d}_i)^2
}{
\sum_{i=1}^{n}(d_i-\bar{d})^2
}
$$

The implementation calculates the squared correlation coefficient returned by `linregress`.

For ordinary linear regression with an intercept and nondegenerate data, this is equivalent to the coefficient of determination.

### 9.5 Representative Temporal Results

For a minimum coherence threshold of 0.5:

| Site | Measurements | Rate (mm/day) | Intercept (mm) | R² |
| --- | ---: | ---: | ---: | ---: |
| A | 4 | -0.300 | -2.000 | 1.000 |
| B | 3 | -0.100 | 0.000 | 1.000 |

The perfect linear fits result from the construction and selection of the synthetic observations.

They do not establish predictive accuracy for real geophysical measurements.

![Temporal displacement analysis](screenshots/time_series.png)

## 10. Scientific Limitations

The computational experiments have several important limitations:

- All displacement measurements are synthetic.
- Gaussian deformation features are not derived from a geomechanical model.
- LOS displacement is not necessarily equivalent to vertical subsidence.
- The noise model does not represent all spatially correlated or atmospheric errors associated with real InSAR observations.
- The missing-data model is simplified.
- Gaussian filtering may suppress scientifically significant small-scale features.
- Reference polygons are imperfect spatial evaluation targets.
- Detection thresholds are not calibrated against real geological observations.
- Temporal regression assumes a constant displacement rate.
- Regression uncertainty and confidence intervals are not currently reported.
- No independent validation against real satellite or ground-based measurements has been performed.

The project should therefore be interpreted as a controlled scientific computing experiment rather than an operational deformation monitoring system.

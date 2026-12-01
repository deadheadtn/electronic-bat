"""
Ultrasonic 2D trilateration localization script.

Reads 5-channel interleaved ADC samples recorded by the PIC32 receiver array,
detects time-of-arrival on the first three ultrasonic receiver channels via
windowed signal-to-noise ratio, and computes the transmitter (x, y) position.
"""

from __future__ import annotations

import argparse
import math
from pathlib import Path
from typing import Sequence, Tuple

import numpy as np

DISTANCE_SCALE = 1.06751967382
DEFAULT_RECEIVERS: Tuple[Tuple[float, float], ...] = (
    (0.0, 70.0),
    (50.0, 0.0),
    (110.0, 50.0),
)


def _signal_to_noise(segment: np.ndarray) -> float:
    """Compute sample mean / std (matching legacy scipy.stats.signaltonoise)."""
    if len(segment) == 0:
        return 0.0
    std = float(np.std(segment))
    if std == 0.0:
        return 0.0
    return float(np.mean(segment)) / std


def detect_arrival_index(
    signal: np.ndarray,
    interval: int = 10,
    snr_threshold: float = 100.0,
) -> int:
    """Return the sample index where the ultrasonic pulse arrives on a channel."""
    num_windows = len(signal) // interval
    candidates = []
    for k in range(num_windows):
        window = signal[k * interval : (k + 1) * interval]
        if _signal_to_noise(window) < snr_threshold:
            candidates.append(k * interval)

    for idx in range(len(candidates) - 1):
        if candidates[idx] > 0 and (candidates[idx + 1] - candidates[idx]) < (interval + 1):
            return candidates[idx]

    if candidates:
        return candidates[0]
    raise ValueError("Could not detect ultrasonic pulse arrival in channel data.")


def detect_distances(
    samples: np.ndarray,
    interval: int = 10,
    snr_threshold: float = 100.0,
    scale: float = DISTANCE_SCALE,
) -> Tuple[float, float, float]:
    """Compute distances (d1, d2, d3) from interleaved 5-channel ADC samples."""
    channels = (samples[0::5], samples[1::5], samples[2::5])
    distances = [
        scale * detect_arrival_index(ch, interval=interval, snr_threshold=snr_threshold)
        for ch in channels
    ]
    return distances[0], distances[1], distances[2]


def _mag(vec: Sequence[float]) -> float:
    return math.hypot(vec[0], vec[1])


def _subvec(a: Sequence[float], b: Sequence[float]) -> Tuple[float, float]:
    return (a[0] - b[0], a[1] - b[1])


def trilaterate_2d(
    r1: float,
    r2: float,
    r3: float,
    receivers: Sequence[Sequence[float]] = DEFAULT_RECEIVERS,
) -> Tuple[float, float]:
    """Compute 2D transmitter coordinates from distances to three receivers."""
    p1, p2, p3 = receivers[0], receivers[1], receivers[2]
    p21 = _subvec(p2, p1)
    d = _mag(p21)
    if d == 0:
        raise ValueError("Receivers 1 and 2 must not be colocated.")

    ex = (p21[0] / d, p21[1] / d)
    p31 = _subvec(p3, p1)
    i = ex[0] * p31[0] + ex[1] * p31[1]

    ey_raw = (p31[0] - i * ex[0], p31[1] - i * ex[1])
    ey_norm = _mag(ey_raw)
    if ey_norm == 0:
        raise ValueError("Receivers must not be collinear.")

    ey = (ey_raw[0] / ey_norm, ey_raw[1] / ey_norm)
    j = ey[0] * p31[0] + ey[1] * p31[1]

    local_x = (r1 ** 2 - r2 ** 2 + d ** 2) / (2.0 * d)
    local_y = (r1 ** 2 - r3 ** 2 + i ** 2 + j ** 2) / (2.0 * j) - (i / j) * local_x

    x = p1[0] + local_x * ex[0] + local_y * ey[0]
    y = p1[1] + local_x * ex[1] + local_y * ey[1]
    return x, y


def main() -> None:
    default_input = Path(__file__).resolve().parent / "outputs" / "test"
    parser = argparse.ArgumentParser(description="2D ultrasonic trilateration localizer")
    parser.add_argument(
        "--input",
        type=Path,
        default=default_input,
        help=f"Path to whitespace-separated ADC capture file (default: {default_input})",
    )
    parser.add_argument(
        "--no-plot",
        action="store_true",
        help="Print coordinates without opening matplotlib windows",
    )
    args = parser.parse_args()

    samples = np.fromfile(str(args.input), dtype=int, count=-1, sep=" ")
    if samples.size == 0:
        raise RuntimeError(f"No samples loaded from {args.input}")

    d1, d2, d3 = detect_distances(samples)
    print(f"Distances: d1={d1:.2f}, d2={d2:.2f}, d3={d3:.2f}")

    x, y = trilaterate_2d(d1, d2, d3)
    print(f"Estimated position: x={x:.2f}, y={y:.2f}")

    if not args.no_plot:
        import matplotlib.pyplot as plt

        for idx in range(3):
            plt.figure(idx + 1)
            plt.plot(samples[idx::5])
            plt.title(f"Receiver {idx + 1}")

        plt.figure(4)
        plt.scatter(x, y, color="red", label="Transmitter")
        for idx, (rx, ry) in enumerate(DEFAULT_RECEIVERS, start=1):
            plt.scatter(rx, ry, label=f"Receiver {idx}")
        plt.legend()
        plt.show()


if __name__ == "__main__":
    main()

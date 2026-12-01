"""Mesures de performance du calcul et des codecs binaires."""

from __future__ import annotations

import random
from time import perf_counter

import pytest

from triangulator.codec import decode_pointset, encode_pointset, encode_triangles
from triangulator.core import triangulate


@pytest.fixture(scope="module")
def points_1000():
    """Construit un ensemble reproductible de mille points."""
    generator = random.Random(2026)
    return [(generator.random(), generator.random()) for _ in range(1000)]


@pytest.mark.perf
def test_perf_triangulation_200_points():
    """Mesure la triangulation d'un ensemble de deux cents points."""
    generator = random.Random(200)
    points = [(generator.random(), generator.random()) for _ in range(200)]

    start = perf_counter()
    triangles = triangulate(points)
    elapsed = perf_counter() - start

    assert triangles
    print(f"triangulate(200 points): {elapsed:.6f} s")


@pytest.mark.perf
def test_perf_triangulation_1000_points(points_1000):
    """Mesure la triangulation d'un ensemble de mille points."""
    start = perf_counter()
    triangles = triangulate(points_1000)
    elapsed = perf_counter() - start

    assert triangles
    print(f"triangulate(1000 points): {elapsed:.6f} s")


@pytest.mark.perf
def test_perf_pointset_encode_decode_1000_points(points_1000):
    """Mesure séparément l'encodage et le décodage de mille points."""
    start = perf_counter()
    payload = encode_pointset(points_1000)
    encode_elapsed = perf_counter() - start

    start = perf_counter()
    decoded_points = decode_pointset(payload)
    decode_elapsed = perf_counter() - start

    assert len(payload) == 4 + 8 * len(points_1000)
    assert len(decoded_points) == len(points_1000)
    print(
        "PointSet codec (1000 points): "
        f"encode {encode_elapsed:.6f} s, decode {decode_elapsed:.6f} s"
    )


@pytest.mark.perf
def test_perf_triangles_encode_1000_points(points_1000):
    """Mesure l'encodage d'une triangulation de mille points."""
    triangles = triangulate(points_1000)

    start = perf_counter()
    payload = encode_triangles(points_1000, triangles)
    elapsed = perf_counter() - start

    expected_size = 4 + 8 * len(points_1000) + 4 + 12 * len(triangles)
    assert len(payload) == expected_size
    print(f"encode_triangles(1000 points): {elapsed:.6f} s")

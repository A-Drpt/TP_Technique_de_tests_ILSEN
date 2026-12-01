"""Conversion des ensembles de points vers et depuis leur format binaire."""

from __future__ import annotations

import struct

# Convention binaire du projet : little-endian pour tous les champs numériques.
_COUNT = struct.Struct("<I")
_POINT = struct.Struct("<ff")
_TRIANGLE = struct.Struct("<III")


def encode_pointset(points: list[tuple[float, float]]) -> bytes:
    """Encode un ensemble de points en binaire (compteur puis coordonnées)."""
    payload = bytearray(_COUNT.pack(len(points)))
    for point in points:
        if len(point) != 2:
            raise ValueError("Each point must contain exactly two coordinates.")
        payload.extend(_POINT.pack(*point))
    return bytes(payload)


def decode_pointset(raw: bytes) -> list[tuple[float, float]]:
    """Décode un PointSet binaire; rejette les structures incomplètes."""
    if not isinstance(raw, bytes) or len(raw) < _COUNT.size:
        raise ValueError("PointSet payload must contain a 4-byte point count.")

    (count,) = _COUNT.unpack_from(raw)
    expected_size = _COUNT.size + count * _POINT.size
    if len(raw) != expected_size:
        raise ValueError("PointSet payload length does not match its point count.")

    return [
        _POINT.unpack_from(raw, _COUNT.size + index * _POINT.size)
        for index in range(count)
    ]


def encode_triangles(
    points: list[tuple[float, float]],
    triangles: list[tuple[int, int, int]],
) -> bytes:
    """Encode les points puis le compteur et les indices des triangles."""
    payload = bytearray(encode_pointset(points))
    payload.extend(_COUNT.pack(len(triangles)))

    for triangle in triangles:
        if len(triangle) != 3:
            raise ValueError("Each triangle must contain exactly three indices.")
        if any(
            not isinstance(index, int) or index < 0 or index >= len(points)
            for index in triangle
        ):
            raise ValueError("Triangle indices must refer to existing points.")
        payload.extend(_TRIANGLE.pack(*triangle))

    return bytes(payload)

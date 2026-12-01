"""Algorithmes géométriques du micro-service Triangulator."""

from __future__ import annotations

from collections import defaultdict

Point = tuple[float, float]
Triangle = tuple[int, int, int]


def _orientation(a: Point, b: Point, c: Point) -> float:
    """Retourne l'orientation et l'aire double signée du triangle ABC."""
    return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])


def _contains_in_circumcircle(
    point: Point, triangle: Triangle, vertices: list[Point]
) -> bool:
    """Indique si un point est dans le cercle circonscrit au triangle."""
    a, b, c = (vertices[index] for index in triangle)
    ax, ay = a[0] - point[0], a[1] - point[1]
    bx, by = b[0] - point[0], b[1] - point[1]
    cx, cy = c[0] - point[0], c[1] - point[1]

    determinant = (
        (ax * ax + ay * ay) * (bx * cy - cx * by)
        - (bx * bx + by * by) * (ax * cy - cx * ay)
        + (cx * cx + cy * cy) * (ax * by - bx * ay)
    )
    if _orientation(a, b, c) < 0:
        determinant = -determinant

    scale = max(abs(ax), abs(ay), abs(bx), abs(by), abs(cx), abs(cy), 1.0)
    tolerance = 1e-12 * scale**4
    return determinant >= -tolerance


def _make_counterclockwise(
    triangle: Triangle, vertices: list[Point]
) -> Triangle | None:
    """Oriente un triangle dans le sens antihoraire ou rejette son aire nulle."""
    a, b, c = triangle
    orientation = _orientation(vertices[a], vertices[b], vertices[c])
    if orientation == 0:
        return None
    return triangle if orientation > 0 else (b, a, c)


def triangulate(points: list[Point]) -> list[Triangle]:
    """Triangulation de Delaunay des points par Bowyer-Watson."""
    unique_points: list[Point] = []
    original_indices: list[int] = []
    point_indices: dict[Point, int] = {}

    for original_index, point in enumerate(points):
        if len(point) != 2:
            raise ValueError("Each point must contain exactly two coordinates.")
        normalized_point = (float(point[0]), float(point[1]))
        if normalized_point not in point_indices:
            point_indices[normalized_point] = len(unique_points)
            unique_points.append(normalized_point)
            original_indices.append(original_index)

    if len(unique_points) < 3:
        return []

    first, second = unique_points[0], unique_points[1]
    if all(_orientation(first, second, point) == 0 for point in unique_points[2:]):
        return []

    min_x = min(point[0] for point in unique_points)
    max_x = max(point[0] for point in unique_points)
    min_y = min(point[1] for point in unique_points)
    max_y = max(point[1] for point in unique_points)
    span = max(max_x - min_x, max_y - min_y)
    center_x = (min_x + max_x) / 2
    center_y = (min_y + max_y) / 2

    super_points = [
        (center_x - 20 * span, center_y - 10 * span),
        (center_x + 20 * span, center_y - 10 * span),
        (center_x, center_y + 20 * span),
    ]
    vertices = [*unique_points, *super_points]
    point_count = len(unique_points)
    triangles: list[Triangle] = [(point_count, point_count + 1, point_count + 2)]

    for point_index, point in enumerate(unique_points):
        bad_triangles = [
            triangle
            for triangle in triangles
            if _contains_in_circumcircle(point, triangle, vertices)
        ]
        boundary_edges: dict[tuple[int, int], int] = defaultdict(int)
        for a, b, c in bad_triangles:
            for edge in ((a, b), (b, c), (c, a)):
                boundary_edges[tuple(sorted(edge))] += 1

        bad_set = set(bad_triangles)
        triangles = [triangle for triangle in triangles if triangle not in bad_set]
        for edge, count in boundary_edges.items():
            if count == 1:
                new_triangle = _make_counterclockwise(
                    (edge[0], edge[1], point_index), vertices
                )
                if new_triangle is not None:
                    triangles.append(new_triangle)

    result: list[Triangle] = []
    for triangle in triangles:
        if any(index >= point_count for index in triangle):
            continue
        result.append(tuple(original_indices[index] for index in triangle))

    return result

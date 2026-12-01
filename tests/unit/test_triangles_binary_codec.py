"""Tests unitaires de l'encodage binaire des `Triangles`."""

from __future__ import annotations

import struct

import pytest


@pytest.fixture
def triangles_codec():
    """Charge les fonctions d'encodage du PointSet et des triangles."""
    try:
        from triangulator.codec import encode_pointset, encode_triangles
    except ModuleNotFoundError:
        pytest.fail("Module `triangulator.codec` absent: codec à implémenter.")
    except ImportError:
        pytest.fail("Fonction `encode_triangles` absente de `triangulator.codec`.")

    return encode_pointset, encode_triangles


def test_encode_triangles_reutilise_le_format_pointset(triangles_codec):
    """L'encodage des triangles commence par le PointSet puis ses indices."""
    encode_pointset, encode_triangles = triangles_codec
    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    payload = encode_triangles(points, [(0, 1, 2)])
    partie_triangles = struct.pack("<IIII", 1, 0, 1, 2)

    assert payload == encode_pointset(points) + partie_triangles


def test_encode_triangles_sans_triangle_ajoute_un_compteur_nul(triangles_codec):
    """Un résultat vide garde les sommets et encode zéro triangle."""
    encode_pointset, encode_triangles = triangles_codec
    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    payload = encode_triangles(points, [])

    assert payload == encode_pointset(points) + struct.pack("<I", 0)


def test_encode_triangles_rejette_un_triangle_incomplet(triangles_codec):
    """Un triangle doit référencer exactement trois sommets."""
    _, encode_triangles = triangles_codec
    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    with pytest.raises(ValueError):
        encode_triangles(points, [(0, 1)])


def test_encode_triangles_rejette_un_indice_inexistant(triangles_codec):
    """Un indice de triangle doit désigner un point du PointSet."""
    _, encode_triangles = triangles_codec
    points = [(0.0, 0.0), (1.0, 0.0), (0.0, 1.0)]

    with pytest.raises(ValueError):
        encode_triangles(points, [(0, 1, 3)])

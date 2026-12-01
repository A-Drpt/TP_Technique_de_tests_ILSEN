"""Tests API du Triangulator (contrat HTTP)."""

from __future__ import annotations

import io
from urllib.error import HTTPError, URLError

import pytest


@pytest.fixture
def api_client():
    """Client Flask de test."""
    try:
        from triangulator.app import app
    except ModuleNotFoundError:
        pytest.fail("Module `triangulator.app` absent: API à implémenter.")

    app.config["TESTING"] = True
    app.config["POINT_SET_MANAGER_URL"] = "http://point-set-manager.test"
    return app.test_client()


def test_get_triangulation_uuid_mal_forme_retourne_400(api_client):
    """Un identifiant invalide doit produire une erreur 400."""
    response = api_client.get("/triangulation/not-a-uuid")

    assert response.status_code == 400


def test_get_triangulation_uuid_mal_forme_retourne_objet_erreur(api_client):
    """Le body d'erreur doit contenir `code` et `message`."""
    response = api_client.get("/triangulation/not-a-uuid")
    payload = response.get_json()

    assert isinstance(payload, dict)
    assert "code" in payload
    assert "message" in payload


def test_get_triangulation_uuid_valide_inexistant_retourne_404(api_client, monkeypatch):
    """UUID valide mais inconnu -> 404."""
    def manager_returns_not_found(request, timeout):
        """Raise a simulated 404 response from the PointSetManager."""
        raise HTTPError(request.full_url, 404, "Not Found", None, io.BytesIO())

    monkeypatch.setattr(
        "triangulator.app.urlopen", manager_returns_not_found, raising=False
    )
    response = api_client.get(
        "/triangulation/123e4567-e89b-12d3-a456-426614174000"
    )

    assert response.status_code == 404


def test_get_triangulation_retourne_les_triangles_en_binaire(api_client, monkeypatch):
    """Un PointSet trouvé est triangulé et renvoyé en binaire."""
    from triangulator.codec import encode_pointset, encode_triangles
    from triangulator.core import triangulate

    point_set_id = "123e4567-e89b-12d3-a456-426614174000"
    points = [(0.0, 0.0), (1.0, 0.0), (0.5, 1.0)]
    requested_urls = []

    def manager_returns_pointset(request, timeout):
        """Return a successful binary response from the PointSetManager."""
        requested_urls.append(request.full_url)
        return io.BytesIO(encode_pointset(points))

    monkeypatch.setattr(
        "triangulator.app.urlopen", manager_returns_pointset, raising=False
    )
    response = api_client.get(f"/triangulation/{point_set_id}")

    assert response.status_code == 200
    assert response.content_type == "application/octet-stream"
    assert requested_urls == [
        f"http://point-set-manager.test/pointset/{point_set_id}"
    ]
    assert response.data == encode_triangles(points, triangulate(points))


def test_get_triangulation_retourne_503_si_le_manager_est_indisponible(
    api_client, monkeypatch
):
    """Une erreur de connexion au PointSetManager produit une réponse 503."""
    def manager_is_unavailable(request, timeout):
        """Raise a URL error for an unavailable PointSetManager."""
        raise URLError("service unavailable")

    monkeypatch.setattr(
        "triangulator.app.urlopen", manager_is_unavailable, raising=False
    )
    response = api_client.get(
        "/triangulation/123e4567-e89b-12d3-a456-426614174000"
    )

    assert response.status_code == 503
    assert response.get_json()["code"] == "POINT_SET_MANAGER_UNAVAILABLE"


def test_get_triangulation_transmet_erreur_503_du_manager(api_client, monkeypatch):
    """Une réponse HTTP 503 du PointSetManager reste une réponse 503."""
    def manager_returns_503(request, timeout):
        """Raise a simulated HTTP 503 response from the PointSetManager."""
        raise HTTPError(request.full_url, 503, "Unavailable", None, io.BytesIO())

    monkeypatch.setattr(
        "triangulator.app.urlopen", manager_returns_503, raising=False
    )
    response = api_client.get(
        "/triangulation/123e4567-e89b-12d3-a456-426614174000"
    )

    assert response.status_code == 503
    assert response.get_json()["code"] == "POINT_SET_MANAGER_UNAVAILABLE"


def test_get_triangulation_retourne_500_si_pointset_binaire_invalide(
    api_client, monkeypatch
):
    """Un PointSet binaire invalide produit une erreur de calcul explicite."""
    def manager_returns_invalid_pointset(request, timeout):
        """Return a truncated PointSet payload."""
        return io.BytesIO(b"\x01\x00")

    monkeypatch.setattr(
        "triangulator.app.urlopen",
        manager_returns_invalid_pointset,
        raising=False,
    )
    response = api_client.get(
        "/triangulation/123e4567-e89b-12d3-a456-426614174000"
    )

    assert response.status_code == 500
    assert response.get_json()["code"] == "TRIANGULATION_FAILED"


def test_post_sur_endpoint_get_uniquement_retourne_405(api_client):
    """L'endpoint de triangulation n'accepte pas POST."""
    response = api_client.post("/triangulation/123e4567-e89b-12d3-a456-426614174000")

    assert response.status_code == 405

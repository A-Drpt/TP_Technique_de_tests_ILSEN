"""API HTTP du micro-service Triangulator."""

from __future__ import annotations

import logging
import os
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
from uuid import UUID

from flask import Flask, Response, current_app, jsonify

from triangulator.codec import decode_pointset, encode_triangles
from triangulator.core import triangulate

app = Flask(__name__)
app.config.from_mapping(
    POINT_SET_MANAGER_URL=os.environ.get(
        "POINT_SET_MANAGER_URL", "http://localhost:5001"
    ),
    POINT_SET_MANAGER_TIMEOUT=5,
)


def _fetch_pointset(point_set_id: str) -> bytes:
    """Récupère les octets d'un PointSet auprès du PointSetManager."""
    base_url = current_app.config["POINT_SET_MANAGER_URL"].rstrip("/")
    request = Request(
        f"{base_url}/pointset/{point_set_id}",
        headers={"Accept": "application/octet-stream"},
    )
    with urlopen(
        request, timeout=current_app.config["POINT_SET_MANAGER_TIMEOUT"]
    ) as response:
        return response.read()


def _error_response(code: str, message: str, status: int) -> tuple[Response, int]:
    """Construit une réponse d'erreur conforme au schéma de l'API."""
    return jsonify({"code": code, "message": message}), status


@app.get("/triangulation/<point_set_id>")
def get_triangulation(point_set_id: str) -> tuple[Response, int] | Response:
    """Récupère un PointSet, le triangule et renvoie sa représentation binaire."""
    try:
        normalized_id = str(UUID(point_set_id))
    except ValueError:
        return _error_response(
            "INVALID_POINTSET_ID", "Invalid PointSetID format.", 400
        )

    try:
        pointset_bytes = _fetch_pointset(normalized_id)
    except HTTPError as error:
        if error.code == 404:
            return _error_response("NOT_FOUND", "PointSet not found.", 404)
        current_app.logger.warning("PointSetManager returned HTTP %s", error.code)
        return _error_response(
            "POINT_SET_MANAGER_UNAVAILABLE",
            "PointSetManager is unavailable.",
            503,
        )
    except (URLError, TimeoutError, OSError):
        current_app.logger.exception("Could not contact PointSetManager")
        return _error_response(
            "POINT_SET_MANAGER_UNAVAILABLE",
            "PointSetManager is unavailable.",
            503,
        )

    try:
        points = decode_pointset(pointset_bytes)
        triangles = triangulate(points)
        result = encode_triangles(points, triangles)
    except Exception:
        logging.getLogger(__name__).exception("Could not compute triangulation")
        return _error_response(
            "TRIANGULATION_FAILED",
            "Triangulation could not be computed for the given point set.",
            500,
        )

    return Response(result, mimetype="application/octet-stream")

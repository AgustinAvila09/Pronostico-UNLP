from flask import jsonify
from werkzeug.exceptions import HTTPException


def error_response(error, message, status, fields=None):
    """Respuesta de error uniforme del contrato (PLAN-EQUIPO #contrato).

    Formato: { "error": "...", "message": "...", "fields": { ... } }
    """
    return jsonify({
        "error": error,
        "message": message,
        "fields": fields or {},
    }), status


def register_error_handlers(app):
    """Hace que los errores HTTP de Flask (404, 405, ...) respeten el formato."""

    @app.errorhandler(HTTPException)
    def handle_http_exception(exc):
        return error_response(
            exc.name.lower().replace(" ", "_"),  # "Not Found" -> "not_found"
            exc.description,
            exc.code,
        )
        
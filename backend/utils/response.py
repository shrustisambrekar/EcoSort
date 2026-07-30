"""
Every API response follows the same envelope, per the project spec:
    { "status": "success" | "error", "message": str, "data": any, "errors": any }
Controllers should return success()/error() directly — routes just pass
the return value straight back to Flask.
"""

from flask import jsonify


def success(data=None, message="Success", status_code=200):
    return jsonify({
        "status": "success",
        "message": message,
        "data": data,
        "errors": None,
    }), status_code


def error(message="Something went wrong", errors=None, status_code=400):
    return jsonify({
        "status": "error",
        "message": message,
        "data": None,
        "errors": errors,
    }), status_code

ERROR_MESSAGES = {
    "BAD_REQUEST": "Invalid query parameter combination.",
    "UNAUTHORIZED": "Missing or invalid access token.",
    "FORBIDDEN": "The resource belongs to another user.",
    "NOT_FOUND": "Resource not found.",
    "METHOD_NOT_ALLOWED": "This endpoint does not support the requested HTTP method.",
    "CONFLICT": "Resource conflict.",
    "VALIDATION_ERROR": "Validation error.",
}

STATUS_BY_ERROR_CODE = {
    "BAD_REQUEST": 400,
    "UNAUTHORIZED": 401,
    "FORBIDDEN": 403,
    "NOT_FOUND": 404,
    "METHOD_NOT_ALLOWED": 405,
    "CONFLICT": 409,
    "VALIDATION_ERROR": 422,
}

REASON_PHRASES = {
    200: "OK",
    201: "Created",
    204: "No Content",
    400: "Bad Request",
    401: "Unauthorized",
    403: "Forbidden",
    404: "Not Found",
    405: "Method Not Allowed",
    409: "Conflict",
    422: "Unprocessable Entity",
}


def validation_error(details):
    return error_response("VALIDATION_ERROR", status=422, details=details)


def error_response(code, status=None, details=None):
    body = {
        "error": {
            "code": code,
            "message": ERROR_MESSAGES[code],
        }
    }
    if details is not None:
        body["error"]["details"] = details
    return status or STATUS_BY_ERROR_CODE[code], body


def reason_phrase(status):
    return REASON_PHRASES.get(status, "OK")

from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import AuthenticationFailed, NotAuthenticated, PermissionDenied
from rest_framework.views import exception_handler


def _first_error_message(data):
    if isinstance(data, dict):
        for value in data.values():
            message = _first_error_message(value)
            if message:
                return message
    if isinstance(data, list) and data:
        return _first_error_message(data[0])
    if data:
        return str(data)
    return "An error occurred."


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)

    if response is None:
        return response

    if isinstance(exc, Http404):
        response.status_code = status.HTTP_404_NOT_FOUND
        response.data = {"error": "Not found."}
        return response

    if isinstance(exc, (AuthenticationFailed, NotAuthenticated)):
        response.status_code = status.HTTP_401_UNAUTHORIZED
    elif isinstance(exc, PermissionDenied):
        response.status_code = status.HTTP_403_FORBIDDEN

    response.data = {"error": _first_error_message(response.data)}
    return response

from rest_framework.views import exception_handler


def _flatten_error(detail):
    if isinstance(detail, list) and detail:
        return _flatten_error(detail[0])

    if isinstance(detail, dict) and detail:
        field, value = next(iter(detail.items()))
        return f"{field}: {_flatten_error(value)}"

    return str(detail)


def custom_exception_handler(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None

    if isinstance(response.data, dict) and "detail" in response.data and "code" in response.data:
        return response

    response.data = {
        "detail": _flatten_error(response.data),
        "code": getattr(exc, "default_code", "error"),
    }
    return response

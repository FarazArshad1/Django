from collections import defaultdict

from django.http import JsonResponse
from pydantic import ValidationError

from .schemas import UserOut


def user_out(user) -> dict:
    """Convert a User object to a UserOut dictionary."""
    return UserOut(id=user.id, username=user.username).model_dump()


def pydantic_errors(exc: ValidationError) -> dict:
    """Convert a ValidationError to a dictionary of errors."""
    errors = defaultdict(list)
    for err in exc.errors():
        loc = err.get("loc")
        field = loc[-1] if loc else "detail"
        errors[field].append(err["msg"])
    return dict(errors)


def json_error(errors: dict, status: int) -> JsonResponse:
    """Return a JSON response with errors."""
    return JsonResponse({"errors": errors}, status=status)

import json

from blog.utils import printError
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError as DjangoValidationError
from django.http import HttpRequest, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from pydantic import ValidationError

from .schemas import LoginIn, RegisterIn
from .utils import json_error, pydantic_errors, user_out


@csrf_exempt
@require_http_methods(["POST"])
def register_user(request: HttpRequest) -> JsonResponse:
    """Register a new User

    Args:
        request (HttpRequest): A simple Http Request

    Returns:
        JsonResponse: A simple Json response
    """
    try:
        try:
            body = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return json_error(error={"message": "Invalid JSON"}, status=400)

        try:
            params = RegisterIn(**body)
        except ValidationError as e:
            printError(e)
            return json_error(errors={"password": list(e.messages)}, status=400)

        if User.objects.filter(username=params.username).exists():
            return json_error(
                errors={"username": "A User with this username already exits"},
                status=400,
            )

        try:
            validate_password(password=params.password)
        except DjangoValidationError as e:
            printError(e)
            return json_error(errors={"password": e.messages}, status=400)

        user = User.objects.create_user(
            username=params.username, password=params.password
        )

        # Login method saves the user id in session using the django session framework
        login(request, user)
        return JsonResponse(user_out(user), status=201)
    except Exception as e:
        printError(e)
        return json_error(errors="An Unexpected Error Occured", status=400)


@csrf_exempt
@require_http_methods(["POST"])
def login_user(request: HttpRequest) -> JsonResponse:
    """Login a user."""
    try:
        try:
            data = json.loads(request.body)
        except (json.JSONDecodeError, UnicodeDecodeError):
            return json_error({"detail": ["Invalid JSON."]}, 400)

        try:
            params = LoginIn(**data)
        except ValidationError as e:
            return json_error(pydantic_errors(e), 400)

        user = authenticate(request, username=params.username, password=params.password)
        if user is None:
            return JsonResponse({"detail": "Invalid username or password."}, status=401)

        login(request, user)
        return JsonResponse(user_out(user), status=200)
    except Exception as e:
        printError(e)
        return json_error(errors="An Unexpected Error Occured", status=400)


@csrf_exempt
@require_http_methods(["POST"])
def logout_user(request: HttpRequest):
    """Logout a user."""
    try:
        logout(request)
        return JsonResponse({}, status=204)
    except Exception as e:
        printError(e)
        return json_error(errors="An Unexpected Error Occured", status=400)


@require_http_methods(["GET"])
def me(request: HttpRequest):
    """Return the current user."""
    if not request.user.is_authenticated:
        return JsonResponse({"detail": "Authentication required."}, status=401)

    return JsonResponse(user_out(request.user), status=200)

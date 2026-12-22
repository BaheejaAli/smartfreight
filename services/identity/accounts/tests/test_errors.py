from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from rest_framework.test import APIRequestFactory

from config.exceptions import AppError


def test_wrong_method_uses_error_format(client):
    response = client.post("/health")

    assert response.status_code == 405
    assert response.json() == {"detail": 'Method "POST" not allowed.', "code": "METHOD_NOT_ALLOWED"}


def test_app_error_uses_error_format():
    @api_view(["GET"])
    @permission_classes([AllowAny])
    def failing_view(request):
        raise AppError("Email not verified.", code="EMAIL_NOT_VERIFIED", status_code=403)

    request = APIRequestFactory().get("/fake")
    response = failing_view(request)

    assert response.status_code == 403
    assert response.data == {"detail": "Email not verified.", "code": "EMAIL_NOT_VERIFIED"}
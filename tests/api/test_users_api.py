import pytest


pytestmark = [pytest.mark.api, pytest.mark.regression]


def test_user_register_empty_body_returns_field_errors(api):
    """Goal: kiểm tra dữ liệu đăng ký bắt buộc.
    Precondition: gửi dữ liệu đăng ký rỗng.
    Expected: trả về 422 và lỗi email, password."""
    response = api.post("/users/register", data={})

    assert response.status == 422, response.text()

    errors = response.json()

    assert "email" in errors, errors
    assert "password" in errors, errors


def test_user_profile_with_token_returns_own_email(
    api,
    auth_headers,
    test_user,
):
    """Goal: kiểm tra truy cập hồ sơ bằng token.
    Precondition: tài khoản riêng đã được tạo và đăng nhập.
    Expected: trả về 200 và đúng email tài khoản."""
    response = api.get(
        "/users/me",
        headers=auth_headers,
    )

    assert response.status == 200, response.text()

    body = response.json()

    assert body["email"] == test_user["email"], body


def test_user_login_valid_credentials_returns_bearer_token(api, test_user):
    """Goal: verify the login endpoint issues a bearer token.
    Precondition: the session fixture has registered a unique test account.
    Expected: a successful response gives a nonempty bearer token."""
    credentials = {"email": test_user["email"], "password": test_user["password"]}
    response = api.post("/users/login", data=credentials)
    assert response.status == 200, f"Login returned HTTP {response.status}"
    body = response.json()
    assert body.get("token_type") == "bearer"
    token = body.get("access_token")
    assert isinstance(token, str) and token.strip(), "Missing access token"

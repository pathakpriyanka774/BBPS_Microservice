from fastapi.testclient import TestClient
from app.main import app


def test_openapi_includes_oauth2():
    client = TestClient(app)
    resp = client.get('/openapi.json')
    assert resp.status_code == 200
    schema = resp.json()
    security_schemes = schema.get('components', {}).get('securitySchemes', {})
    # There should be at least one OAuth2 security scheme (created by OAuth2PasswordBearer dependency)
    assert any(scheme.get('type') == 'oauth2' for scheme in security_schemes.values())


def test_protected_path_has_security():
    client = TestClient(app)
    resp = client.get('/openapi.json')
    schema = resp.json()
    paths = schema.get('paths', {})
    # Find at least one endpoint that requires security (uses get_current_client dependency in docs)
    secured_endpoints = []
    for path, methods in paths.items():
        for method, op in methods.items():
            if 'security' in op:
                secured_endpoints.append((path, method))
    assert len(secured_endpoints) >= 1

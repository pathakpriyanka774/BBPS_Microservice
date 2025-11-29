from app.main import app

# Generate OpenAPI schema
schema = app.openapi()

# Print relevant parts to verify OAuth2 security
print('Components security schemes:', schema.get('components', {}).get('securitySchemes'))

# Show paths that have security set
secured_paths = {path: ops for path, ops in schema.get('paths', {}).items() if any('security' in op for op in ops.values())}
print('\nSecured paths count:', len(secured_paths))
for path, ops in secured_paths.items():
    print(path)

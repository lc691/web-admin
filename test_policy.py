# test_policy.py
from app.core.config import settings
from app.core.policy_loader import load_policy

# Cek config
print("PUBLIC_EXACT:", settings.get_public_exact())

# Cek policy
policy = load_policy()
path = "/songs/youtube-generator"
result = policy.is_public(path)

print(f"\nPath: {path}")
print(f"Is Public: {result}")
print("=" * 50)

# Debug is_public step by step
print("\nDEBUG:")
print(f"1. Check in PUBLIC_PATHS: {path in settings.get_public_paths()}")
print(f"2. Check in PUBLIC_EXACT: {path in settings.get_public_exact()}")
print(f"3. Check in PUBLIC_PATH_PREFIXES: {any(path.startswith(p) for p in settings.get_public_prefixes())}")
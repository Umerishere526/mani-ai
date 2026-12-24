# ABOUTME: Prints the API's OpenAPI schema as JSON, the contract the mobile app's types are generated from.
# ABOUTME: Usage: python scripts/openapi_schema.py (connects to nothing; the app's settings must be readable).

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from main import app  # noqa: E402

json.dump(app.openapi(), sys.stdout, indent=2, sort_keys=True)

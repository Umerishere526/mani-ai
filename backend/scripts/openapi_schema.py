# ABOUTME: Prints the API's OpenAPI schema as JSON, the contract the mobile app's types are generated from.
# ABOUTME: Usage: python scripts/openapi_schema.py (needs no database and no settings).

import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from main import app  # noqa: E402

json.dump(app.openapi(), sys.stdout, indent=2, sort_keys=True)

import os
import sys

# ensure project root is on sys.path so `import app` works when running
# this script from the `scripts/` folder or other contexts
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from fastapi.testclient import TestClient
from app.main import app


def run_tests():
    client = TestClient(app)

    print("Creating user via POST /users/")
    r = client.post("/users/", json={"name": "AutomatedUser"})
    print("POST status:", r.status_code)
    print(r.json())

    print("\nFetching users via GET /users/")
    r2 = client.get("/users/")
    print("GET status:", r2.status_code)
    print(r2.json())


if __name__ == "__main__":
    run_tests()

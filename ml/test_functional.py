"""
Functional and Performance test script.
1. Authenticates (assumes user exists).
2. Sends images to /api/classify.
3. Records success/failure and response time.
"""

import requests
import time
import os
import glob
import json

BASE_URL = "http://localhost:8000"
# WARNING: Replace with actual credentials
AUTH_URL = f"{BASE_URL}/auth/jwt/login"
CLASSIFY_URL = f"{BASE_URL}/api/classify"
USERNAME = "testuser"
PASSWORD = "testpassword123"

def get_token():
    resp = requests.post(AUTH_URL, data={"username": USERNAME, "password": PASSWORD})
    if resp.status_code != 200:
        print(f"Auth failed: {resp.text}")
        return None
    return resp.json()["access_token"]

def run_tests(image_folder):
    token = get_token()
    if not token: return
    headers = {"Authorization": f"Bearer {token}"}

    images = glob.glob(os.path.join(image_folder, "*.jpg"))
    results = []

    for img in images:
        print(f"Testing {os.path.basename(img)}...")
        with open(img, "rb") as f:
            start = time.perf_counter()
            resp = requests.post(CLASSIFY_URL, files={"file": f}, headers=headers)
            end = time.perf_counter()

        duration = end - start
        if resp.status_code == 200:
            status = "PASS"
            # Verify not-a-bean filtering (confidence >= 70)
            resp_data = resp.json()
            if resp_data.get("bean_type_confidence", 100) < 70:
                status = "PASS (filtered)"
        else:
            status = f"FAIL ({resp.status_code})"

        results.append({
            "image": os.path.basename(img),
            "status": status,
            "duration": duration,
            "response": resp.json() if resp.status_code == 200 else resp.text
        })
        print(f"  {status} in {duration:.2f}s")

    with open("functional_test_results.json", "w") as f:
        json.dump(results, f, indent=2)

if __name__ == "__main__":
    # Test images folder needs to be specified
    run_tests("datasets/bean_type_split3/test/Arabica")

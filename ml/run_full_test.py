import os
import requests
import json
import time

# Test Credentials
EMAIL = "jessajane@gmail.com"
PASSWORD = "12075"

# Paths
BASE_URL = "http://localhost:8000"
LOGIN_URL = f"{BASE_URL}/auth/jwt/login"
CLASSIFY_URL = f"{BASE_URL}/api/classify"
TEST_DIR = "bean_testing"

def get_auth_token():
    print(f"Logging in as {EMAIL}...")
    try:
        response = requests.post(
            LOGIN_URL,
            data={"username": EMAIL, "password": PASSWORD},
            headers={"Content-Type": "application/x-www-form-urlencoded"}
        )
        if response.status_code == 200:
            token = response.json().get("access_token")
            print("Login successful.")
            return token
        else:
            print(f"Login failed: {response.status_code} - {response.text}")
            return None
    except Exception as e:
        print(f"Error connecting to backend: {e}")
        return None

def test_system():
    headers = get_auth_token()
    if not headers:
        print("Aborting tests: Could not obtain auth token")
        return

    results = {}
    print("\nStarting evaluation...")

    for bean_type in os.listdir(TEST_DIR):
        results[bean_type] = {}
        type_dir = os.path.join(TEST_DIR, bean_type)

        for defect in os.listdir(type_dir):
            results[bean_type][defect] = {"total": 0, "correct_type": 0, "correct_defect": 0, "failed": 0}
            defect_dir = os.path.join(type_dir, defect)

            images = [f for f in os.listdir(defect_dir) if f.lower().endswith(('.jpg', '.jpeg', '.png'))]
            for img_name in images:
                img_path = os.path.join(defect_dir, img_name)
                results[bean_type][defect]["total"] += 1

                with open(img_path, "rb") as f:
                    start = time.perf_counter()
                    resp = requests.post(CLASSIFY_URL, files={"file": f}, headers=headers)
                    end = time.perf_counter()

                if resp.status_code == 200:
                    data = resp.json()
                    pred_type = data.get("bean_type")
                    pred_defect = data.get("defect_category")

                    # Debug info
                    print(f"  {bean_type}/{defect}/{img_name} -> {pred_type}/{pred_defect} ({end-start:.2f}s)")

                    if pred_type and pred_type.lower() == bean_type.lower():
                        results[bean_type][defect]["correct_type"] += 1

                    if pred_defect and pred_defect.lower() == defect.lower():
                        results[bean_type][defect]["correct_defect"] += 1

                else:
                    results[bean_type][defect]["failed"] += 1
                    print(f"  Request failed: {bean_type}/{defect}/{img_name} - {resp.status_code}")

    print("\n" + "="*50)
    print("FINAL TEST SUMMARY")
    print("="*50)

    overall_total = 0
    overall_type_correct = 0
    overall_defect_correct = 0

    for b_type, defects in results.items():
        print(f"\nSPECIES: {b_type}")
        for d_name, stats in defects.items():
            if stats["total"] == 0: continue
            type_acc = (stats["correct_type"] / stats["total"]) * 100
            def_acc = (stats["correct_defect"] / stats["total"]) * 100
            print(f"  {d_name:15} | Type: {type_acc:5.1f}% | Defect: {def_acc:5.1f}% | n={stats['total']}")

            overall_total += stats["total"]
            overall_type_correct += stats["correct_type"]
            overall_defect_correct += stats["correct_defect"]

    if overall_total > 0:
        print("\n" + "="*50)
        print(f"OVERALL ACCURACY (n={overall_total})")
        print(f"Bean Type Classification: {(overall_type_correct/overall_total)*100:.1f}%")
        print(f"Defect Classification: {(overall_defect_correct/overall_total)*100:.1f}%")
        print("="*50)

if __name__ == "__main__":
    test_system()

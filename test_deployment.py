#!/usr/bin/env python3
"""اختبار التطبيق بعد النشر على Render"""

import requests
import sys

# ⚠️ غيّر هذا الرابط بعد النشر
BASE_URL = "https://your-app-name.onrender.com"

print("=" * 70)
print("🧪 اختبار التطبيق بعد النشر")
print("=" * 70)
print()

tests = []

# Test 1: Health Check
print("📡 Test 1: Health Check...")
try:
    response = requests.get(f"{BASE_URL}/health", timeout=60)
    if response.status_code == 200:
        print("   ✅ Health check passed")
        tests.append(True)
    else:
        print(f"   ❌ Failed: {response.status_code}")
        tests.append(False)
except Exception as e:
    print(f"   ❌ Error: {e}")
    tests.append(False)

# Test 2: Login
print("📡 Test 2: Login...")
try:
    response = requests.post(
        f"{BASE_URL}/api/v1/auth/login",
        json={
            "email": "admin@b2b-pipeline.com",
            "password": "Admin@123!"
        },
        timeout=60
    )
    if response.status_code == 200:
        token = response.json()["access_token"]
        print(f"   ✅ Login successful")
        tests.append(True)
    else:
        print(f"   ❌ Failed: {response.status_code}")
        tests.append(False)
except Exception as e:
    print(f"   ❌ Error: {e}")
    tests.append(False)

print()
print("=" * 70)
passed = sum(tests)
total = len(tests)
print(f"✅ Passed: {passed}/{total}")

if passed == total:
    print()
    print("🎉 جميع الاختبارات ناجحة!")
    sys.exit(0)
else:
    print()
    print("⚠️  بعض الاختبارات فشلت")
    sys.exit(1)
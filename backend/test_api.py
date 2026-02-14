"""
Simplify Payroll - Test Script
Tests all major API endpoints after starting the backend
"""

import requests
import json
import sys
from datetime import date

# Configuration
BASE_URL = "http://localhost:8000"
API_PREFIX = "/api/india-payroll"


def print_header(title: str):
    """Print formatted header"""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_response(response, title: str):
    """Print formatted API response"""
    print(f"\n📍 {title}")
    print(f"   Status: {response.status_code}")
    try:
        data = response.json()
        print(f"   Response: {json.dumps(data, indent=2, default=str)[:500]}...")
    except:
        print(f"   Response: {response.text[:200]}...")


def test_root():
    """Test root endpoint"""
    print_header("Testing Root Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/")
        print_response(response, "GET /")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_health():
    """Test health endpoint"""
    print_header("Testing Health Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print_response(response, "GET /health")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_api_status():
    """Test API status endpoint"""
    print_header("Testing API Status Endpoint")
    try:
        response = requests.get(f"{BASE_URL}/api/status")
        print_response(response, "GET /api/status")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_india_payroll_health():
    """Test India payroll health endpoint"""
    print_header("Testing India Payroll Health")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/health")
        print_response(response, f"GET {API_PREFIX}/health")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_quick_calculation():
    """Test quick payroll calculation"""
    print_header("Testing Quick Calculation")
    try:
        payload = {
            "basic_salary": 25000,
            "gross_salary": 42000,
            "state": "MH",
            "tax_regime": "new"
        }
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/calculate/quick",
            json=payload
        )
        print_response(response, f"POST {API_PREFIX}/calculate/quick")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_pf_calculation():
    """Test PF calculation"""
    print_header("Testing PF Calculation")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/calculate/pf?basic_salary=20000")
        print_response(response, f"GET {API_PREFIX}/calculate/pf?basic_salary=20000")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_esi_calculation():
    """Test ESI calculation"""
    print_header("Testing ESI Calculation")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/calculate/esi?gross_salary=18000")
        print_response(response, f"GET {API_PREFIX}/calculate/esi?gross_salary=18000")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_pt_calculation():
    """Test Professional Tax calculation"""
    print_header("Testing Professional Tax Calculation")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/calculate/professional-tax?gross_salary=35000&state=Maharashtra")
        print_response(response, f"GET {API_PREFIX}/calculate/professional-tax")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_gratuity_calculation():
    """Test Gratuity calculation"""
    print_header("Testing Gratuity Calculation")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/calculate/gratuity?basic_salary=30000&years_of_service=5.5")
        print_response(response, f"GET {API_PREFIX}/calculate/gratuity")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_tds_calculation():
    """Test TDS calculation"""
    print_header("Testing TDS Calculation")
    try:
        response = requests.get(
            f"{BASE_URL}{API_PREFIX}/calculate/tds?annual_gross=800000&tax_regime=new"
        )
        print_response(response, f"GET {API_PREFIX}/calculate/tds")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_tds_comparison():
    """Test TDS regime comparison"""
    print_header("Testing TDS Regime Comparison")
    try:
        payload = {
            "annual_gross": 1200000,
            "section80C": 150000,
            "section80D": 50000,
            "hra_exemption": 100000
        }
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/calculate/tds-comparison",
            json=payload
        )
        print_response(response, f"POST {API_PREFIX}/calculate/tds-comparison")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_statutory_rates():
    """Test statutory rates configuration"""
    print_header("Testing Statutory Rates Config")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/config/statutory-rates")
        print_response(response, f"GET {API_PREFIX}/config/statutory-rates")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_pt_slabs():
    """Test PT slabs configuration"""
    print_header("Testing PT Slabs Config")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/config/professional-tax/Maharashtra")
        print_response(response, f"GET {API_PREFIX}/config/professional-tax/Maharashtra")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_tax_slabs():
    """Test tax slabs configuration"""
    print_header("Testing Tax Slabs Config")
    try:
        response = requests.get(f"{BASE_URL}{API_PREFIX}/config/tax-slabs/new")
        print_response(response, f"GET {API_PREFIX}/config/tax-slabs/new")
        return response.status_code == 200
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def test_single_employee_calculation():
    """Test single employee payroll calculation"""
    print_header("Testing Single Employee Calculation")
    try:
        payload = {
            "employee_id": "00000000-0000-0000-0000-000000000001",
            "month": 12,
            "year": 2025,
            "preview_mode": True
        }
        response = requests.post(
            f"{BASE_URL}{API_PREFIX}/calculate/single",
            json=payload
        )
        print_response(response, f"POST {API_PREFIX}/calculate/single")
        # Even 404 (employee not found) is acceptable for this test
        return response.status_code in [200, 404]
    except Exception as e:
        print(f"   ❌ Error: {e}")
        return False


def run_all_tests():
    """Run all tests"""
    print("\n" + "🚀" * 30)
    print("\n    SIMPLIFY PAYROLL - API TEST SUITE")
    print("\n" + "🚀" * 30)
    
    tests = [
        ("Root Endpoint", test_root),
        ("Health Check", test_health),
        ("API Status", test_api_status),
        ("India Payroll Health", test_india_payroll_health),
        ("Quick Calculation", test_quick_calculation),
        ("PF Calculation", test_pf_calculation),
        ("ESI Calculation", test_esi_calculation),
        ("Professional Tax", test_pt_calculation),
        ("Gratuity Calculation", test_gratuity_calculation),
        ("TDS Calculation", test_tds_calculation),
        ("TDS Comparison", test_tds_comparison),
        ("Statutory Rates", test_statutory_rates),
        ("PT Slabs", test_pt_slabs),
        ("Tax Slabs", test_tax_slabs),
        ("Single Employee", test_single_employee_calculation),
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, "✅ PASS" if success else "❌ FAIL"))
        except Exception as e:
            results.append((test_name, f"❌ ERROR: {e}"))
    
    # Print summary
    print_header("TEST RESULTS SUMMARY")
    
    passed = 0
    failed = 0
    
    for test_name, result in results:
        status = "✅" if "PASS" in result else "❌"
        print(f"   {status} {test_name}: {result}")
        if "PASS" in result:
            passed += 1
        else:
            failed += 1
    
    print("\n" + "-" * 40)
    print(f"   Total: {len(results)} | Passed: {passed} | Failed: {failed}")
    print("-" * 40)
    
    if failed == 0:
        print("\n   🎉 All tests passed!")
    else:
        print(f"\n   ⚠️  {failed} test(s) failed. Check the output above.")
    
    return failed == 0


if __name__ == "__main__":
    print("\n" + "=" * 60)
    print("   SIMPLIFY PAYROLL - TEST SCRIPT")
    print("   Make sure the backend is running on http://localhost:8000")
    print("=" * 60)
    
    # Check if server is running
    try:
        response = requests.get(f"{BASE_URL}/", timeout=3)
        print("\n   ✅ Server is running!")
    except requests.exceptions.ConnectionError:
        print("\n   ❌ Server is not running!")
        print("   Please start the backend first with:")
        print("   cd backend && uvicorn main:app --reload")
        sys.exit(1)
    except Exception as e:
        print(f"\n   ❌ Error connecting to server: {e}")
        sys.exit(1)
    
    # Run tests
    success = run_all_tests()
    
    sys.exit(0 if success else 1)

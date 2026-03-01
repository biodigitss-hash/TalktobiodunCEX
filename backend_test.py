#!/usr/bin/env python3
"""
Backend API Testing for Crypto Arbitrage Bot - High-Spread Token Trading Features
Testing the newly implemented high-spread token trading functionality.
"""

import requests
import json
import sys
from typing import Dict, Any

# Use the production URL from frontend/.env
BASE_URL = "https://trading-bot-analyzer-2.preview.emergentagent.com/api"

def make_request(method: str, endpoint: str, data: Dict[Any, Any] = None, headers: Dict[str, str] = None) -> Dict[Any, Any]:
    """Make HTTP request and handle errors"""
    url = f"{BASE_URL}{endpoint}"
    
    try:
        if method.upper() == "GET":
            response = requests.get(url, headers=headers)
        elif method.upper() == "POST":
            response = requests.post(url, json=data, headers=headers)
        elif method.upper() == "PUT":
            response = requests.put(url, json=data, headers=headers)
        elif method.upper() == "DELETE":
            response = requests.delete(url, headers=headers)
        else:
            return {"error": f"Unsupported method: {method}"}
            
        return {
            "status_code": response.status_code,
            "data": response.json() if response.content else {},
            "success": 200 <= response.status_code < 300
        }
    except requests.exceptions.RequestException as e:
        return {"error": f"Request failed: {str(e)}", "success": False}
    except json.JSONDecodeError:
        return {"error": "Invalid JSON response", "success": False, "status_code": response.status_code if 'response' in locals() else 500}

def test_settings_api():
    """Test 1: Settings API - GET /api/settings and verify new settings"""
    print("🧪 Testing 1: Settings API...")
    
    result = make_request("GET", "/settings")
    
    if not result.get("success"):
        print(f"❌ GET /api/settings failed: {result.get('error', 'Unknown error')}")
        return False
    
    settings = result["data"]
    
    # Verify specific high-spread token settings
    expected_settings = {
        "stop_loss_spread": 20.0,
        "min_spread_threshold": 40.0,
        "target_sell_spread": 60.0,
        "slippage_tolerance": 5.0,
        "opportunity_refresh_interval": 300,
        "opportunity_max_age_minutes": 5,
        "max_price_age_seconds": 30,
        "aggressive_slippage_check": True
    }
    
    issues = []
    for key, expected_value in expected_settings.items():
        actual_value = settings.get(key)
        if actual_value != expected_value:
            issues.append(f"  - {key}: expected {expected_value}, got {actual_value}")
    
    if issues:
        print(f"❌ Settings validation failed:")
        for issue in issues:
            print(issue)
        return False
    
    print("✅ GET /api/settings - All high-spread token settings correct")
    return True

def test_settings_update():
    """Test 2: Settings Update - PUT /api/settings with stop_loss_spread update"""
    print("🧪 Testing 2: Settings Update...")
    
    # Test updating stop_loss_spread to 25
    update_data = {"stop_loss_spread": 25.0}
    
    result = make_request("PUT", "/settings", update_data)
    
    if not result.get("success"):
        print(f"❌ PUT /api/settings failed: {result.get('error', 'Unknown error')}")
        return False
    
    # Verify the update persisted
    get_result = make_request("GET", "/settings")
    if not get_result.get("success"):
        print(f"❌ GET /api/settings after update failed: {get_result.get('error', 'Unknown error')}")
        return False
    
    updated_settings = get_result["data"]
    if updated_settings.get("stop_loss_spread") != 25.0:
        print(f"❌ Settings update not persisted: expected 25.0, got {updated_settings.get('stop_loss_spread')}")
        return False
    
    # Reset back to original value
    reset_result = make_request("PUT", "/settings", {"stop_loss_spread": 20.0})
    if not reset_result.get("success"):
        print("⚠️ Warning: Could not reset stop_loss_spread back to 20.0")
    
    print("✅ PUT /api/settings - Settings update and persistence working")
    return True

def test_refresh_endpoint():
    """Test 3: New Refresh Endpoint - POST /api/arbitrage/refresh"""
    print("🧪 Testing 3: Refresh Opportunities Endpoint...")
    
    result = make_request("POST", "/arbitrage/refresh")
    
    if not result.get("success"):
        print(f"❌ POST /api/arbitrage/refresh failed: {result.get('error', 'Unknown error')}")
        return False
    
    data = result["data"]
    
    # Verify response structure
    required_fields = ["status", "old_opportunities_cleared", "new_opportunities_found"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        print(f"❌ Missing required fields in response: {missing_fields}")
        return False
    
    if data.get("status") != "refreshed":
        print(f"❌ Unexpected status: expected 'refreshed', got '{data.get('status')}'")
        return False
    
    # Check that counts are non-negative integers
    old_count = data.get("old_opportunities_cleared")
    new_count = data.get("new_opportunities_found")
    
    if not isinstance(old_count, int) or old_count < 0:
        print(f"❌ Invalid old_opportunities_cleared: {old_count}")
        return False
    
    if not isinstance(new_count, int) or new_count < 0:
        print(f"❌ Invalid new_opportunities_found: {new_count}")
        return False
    
    print(f"✅ POST /api/arbitrage/refresh - Status: {data['status']}, Cleared: {old_count}, Found: {new_count}")
    return True

def test_clear_old_opportunities():
    """Test 4: Clear Old Opportunities - DELETE /api/arbitrage/opportunities/clear-old"""
    print("🧪 Testing 4: Clear Old Opportunities Endpoint...")
    
    result = make_request("DELETE", "/arbitrage/opportunities/clear-old")
    
    if not result.get("success"):
        print(f"❌ DELETE /api/arbitrage/opportunities/clear-old failed: {result.get('error', 'Unknown error')}")
        return False
    
    data = result["data"]
    
    # Verify response structure
    required_fields = ["status", "deleted_count", "max_age_minutes"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        print(f"❌ Missing required fields in response: {missing_fields}")
        return False
    
    if data.get("status") != "cleared":
        print(f"❌ Unexpected status: expected 'cleared', got '{data.get('status')}'")
        return False
    
    # Check that counts are non-negative integers
    deleted_count = data.get("deleted_count")
    max_age = data.get("max_age_minutes")
    
    if not isinstance(deleted_count, int) or deleted_count < 0:
        print(f"❌ Invalid deleted_count: {deleted_count}")
        return False
    
    if not isinstance(max_age, (int, float)) or max_age <= 0:
        print(f"❌ Invalid max_age_minutes: {max_age}")
        return False
    
    print(f"✅ DELETE /api/arbitrage/opportunities/clear-old - Status: {data['status']}, Deleted: {deleted_count}, Max Age: {max_age} minutes")
    return True

def test_health_check():
    """Test 5: Health Check - GET /api/health with BSC connections"""
    print("🧪 Testing 5: Health Check...")
    
    result = make_request("GET", "/health")
    
    if not result.get("success"):
        print(f"❌ GET /api/health failed: {result.get('error', 'Unknown error')}")
        return False
    
    data = result["data"]
    
    # Verify response structure
    required_fields = ["status", "bsc_mainnet_connected", "bsc_testnet_connected"]
    missing_fields = [field for field in required_fields if field not in data]
    
    if missing_fields:
        print(f"❌ Missing required fields in response: {missing_fields}")
        return False
    
    if data.get("status") != "healthy":
        print(f"❌ Unhealthy status: {data.get('status')}")
        return False
    
    # Check BSC connections
    mainnet_connected = data.get("bsc_mainnet_connected")
    testnet_connected = data.get("bsc_testnet_connected")
    
    if not isinstance(mainnet_connected, bool):
        print(f"❌ Invalid bsc_mainnet_connected: {mainnet_connected}")
        return False
    
    if not isinstance(testnet_connected, bool):
        print(f"❌ Invalid bsc_testnet_connected: {testnet_connected}")
        return False
    
    print(f"✅ GET /api/health - Status: {data['status']}, BSC Mainnet: {mainnet_connected}, BSC Testnet: {testnet_connected}")
    return True

def run_all_tests():
    """Run all tests and return results"""
    print("🚀 Starting High-Spread Token Trading Features Tests...")
    print(f"Base URL: {BASE_URL}")
    print("="*70)
    
    tests = [
        ("Settings API (GET)", test_settings_api),
        ("Settings Update (PUT)", test_settings_update), 
        ("Refresh Opportunities (POST)", test_refresh_endpoint),
        ("Clear Old Opportunities (DELETE)", test_clear_old_opportunities),
        ("Health Check (GET)", test_health_check)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            success = test_func()
            results.append((test_name, success))
        except Exception as e:
            print(f"❌ {test_name} - Exception: {str(e)}")
            results.append((test_name, False))
        print()
    
    # Summary
    print("="*70)
    print("📊 Test Results Summary:")
    print("="*70)
    
    passed = 0
    failed = 0
    
    for test_name, success in results:
        status = "✅ PASS" if success else "❌ FAIL"
        print(f"{status}: {test_name}")
        if success:
            passed += 1
        else:
            failed += 1
    
    print("="*70)
    print(f"Total Tests: {len(results)}")
    print(f"✅ Passed: {passed}")
    print(f"❌ Failed: {failed}")
    
    if failed == 0:
        print("🎉 ALL TESTS PASSED!")
        return True
    else:
        print(f"💥 {failed} TEST(S) FAILED!")
        return False

if __name__ == "__main__":
    success = run_all_tests()
    sys.exit(0 if success else 1)
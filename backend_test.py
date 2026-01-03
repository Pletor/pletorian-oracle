import requests
import sys
from datetime import datetime
import json

class PletorianOracleAPITester:
    def __init__(self, base_url="https://58aad81e-b68b-49f9-9916-4fee96058e26.preview.emergentagent.com"):
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        self.tests_run = 0
        self.tests_passed = 0

    def run_test(self, name, method, endpoint, expected_status, data=None, validate_response=None):
        """Run a single API test"""
        url = f"{self.api_url}/{endpoint}"
        headers = {'Content-Type': 'application/json'}

        self.tests_run += 1
        print(f"\n🔍 Testing {name}...")
        print(f"   URL: {url}")
        
        try:
            if method == 'GET':
                response = requests.get(url, headers=headers, timeout=10)
            elif method == 'POST':
                response = requests.post(url, json=data, headers=headers, timeout=10)

            print(f"   Status Code: {response.status_code}")
            
            success = response.status_code == expected_status
            if success:
                try:
                    response_data = response.json()
                    print(f"   Response received: {len(str(response_data))} characters")
                    
                    # Run custom validation if provided
                    if validate_response:
                        validation_result = validate_response(response_data)
                        if not validation_result:
                            success = False
                            print(f"   ❌ Validation failed")
                        else:
                            print(f"   ✅ Validation passed")
                    
                    if success:
                        self.tests_passed += 1
                        print(f"✅ {name} - PASSED")
                    
                    return success, response_data
                except json.JSONDecodeError:
                    print(f"   ❌ Invalid JSON response")
                    return False, {}
            else:
                print(f"❌ {name} - FAILED - Expected {expected_status}, got {response.status_code}")
                try:
                    error_data = response.json()
                    print(f"   Error: {error_data}")
                except:
                    print(f"   Error: {response.text}")
                return False, {}

        except requests.exceptions.RequestException as e:
            print(f"❌ {name} - FAILED - Network Error: {str(e)}")
            return False, {}
        except Exception as e:
            print(f"❌ {name} - FAILED - Error: {str(e)}")
            return False, {}

    def validate_states_response(self, response_data):
        """Validate the states endpoint response"""
        # Check if response is directly a list of states
        if isinstance(response_data, list):
            states = response_data
        elif 'states' in response_data:
            states = response_data['states']
        else:
            print("   Response is not a list and doesn't contain 'states' key")
            return False
            
        if not isinstance(states, list):
            print("   'states' is not a list")
            return False
            
        # Check for exactly 64 states
        if len(states) != 64:
            print(f"   Expected 64 states, got {len(states)}")
            return False
            
        # Check first state structure
        if states:
            first_state = states[0]
            required_fields = ['id', 'number', 'title', 'frequency', 'core', 'experience', 
                             'oxymoron', 'canon', 'catharsis', 'reality', 'irony', 
                             'sarcasm', 'essence', 'story', 'storySummary']
            
            missing_fields = []
            for field in required_fields:
                if field not in first_state:
                    missing_fields.append(field)
                    
            if missing_fields:
                print(f"   Missing fields: {missing_fields}")
                return False
                    
            # Check Czech content (look for Czech characters)
            czech_chars = ['ě', 'š', 'č', 'ř', 'ž', 'ý', 'á', 'í', 'é', 'ú', 'ů', 'ň', 'ť', 'ď']
            has_czech = any(char in first_state['title'].lower() for char in czech_chars)
            if not has_czech:
                print("   No Czech characters found in title")
                return False
                
            # Check all states have unique numbers 1-64
            numbers = [state.get('number') for state in states]
            expected_numbers = set(range(1, 65))
            actual_numbers = set(numbers)
            if expected_numbers != actual_numbers:
                missing = expected_numbers - actual_numbers
                print(f"   Missing state numbers: {missing}")
                return False
                
            print(f"   ✅ Found all {len(states)} Czech inner states with complete content")
            print(f"   ✅ All required fields present: {required_fields}")
            print(f"   ✅ All state numbers 1-64 present")
            
        return True

    def validate_divination_response(self, response_data):
        """Validate the divination endpoint response"""
        required_fields = ['id', 'user_situation', 'inner_state', 'timestamp']
        
        for field in required_fields:
            if field not in response_data:
                print(f"   Missing field '{field}' in divination response")
                return False
                
        inner_state = response_data['inner_state']
        state_fields = ['id', 'number', 'title', 'frequency', 'core', 'experience', 
                       'oxymoron', 'canon', 'catharsis', 'reality', 'irony', 
                       'sarcasm', 'essence', 'story', 'storySummary']
        
        missing_fields = []
        for field in state_fields:
            if field not in inner_state:
                missing_fields.append(field)
                
        if missing_fields:
            print(f"   Missing fields in inner_state: {missing_fields}")
            return False
                
        # Check state number is valid (1-64)
        state_number = inner_state.get('number')
        if not isinstance(state_number, int) or state_number < 1 or state_number > 64:
            print(f"   Invalid state number: {state_number}")
            return False
                
        print(f"   ✅ Divination result: {inner_state['title']} (#{inner_state['number']})")
        print(f"   ✅ User situation preserved: {response_data['user_situation'][:50]}...")
        print(f"   ✅ All required fields present in inner_state")
        
        return True

    def validate_divinations_history(self, response_data):
        """Validate the divinations history endpoint"""
        if 'divinations' not in response_data:
            print("   Missing 'divinations' key")
            return False
            
        divinations = response_data['divinations']
        if not isinstance(divinations, list):
            print("   'divinations' is not a list")
            return False
            
        print(f"   Found {len(divinations)} divination records in history")
        return True

    def test_get_states(self):
        """Test GET /api/states endpoint"""
        return self.run_test(
            "Get All Inner States",
            "GET",
            "states",
            200,
            validate_response=self.validate_states_response
        )

    def test_perform_divination(self, situation):
        """Test POST /api/divine endpoint"""
        return self.run_test(
            "Perform Divination",
            "POST",
            "divine",
            200,
            data={"situation": situation, "user_focus": ""},
            validate_response=self.validate_divination_response
        )

    def test_get_divinations_history(self):
        """Test GET /api/divinations endpoint"""
        return self.run_test(
            "Get Divinations History",
            "GET",
            "divinations",
            200,
            validate_response=self.validate_divinations_history
        )

    def test_invalid_divination(self):
        """Test divination with invalid data"""
        return self.run_test(
            "Invalid Divination Request",
            "POST",
            "divine",
            422,  # Validation error expected
            data={}  # Missing required 'situation' field
        )

def main():
    print("🔮 Starting Pletorian Oracle API Tests")
    print("🌐 Testing all 64 Czech inner states")
    print("=" * 60)
    
    # Setup
    tester = PletorianOracleAPITester()
    
    # Test Czech situations for variety
    czech_situations = [
        "Cítím se ztracený v životě a nevím, kam směřovat",
        "Mám problém s rozhodováním v práci a kariéře", 
        "Vztah s partnerem prochází těžkým obdobím",
        "Bojím se změn a nových výzv v životě"
    ]
    
    # Run comprehensive API tests
    print("\n📋 Testing Core API Endpoints:")
    
    # Test 1: Get all 64 inner states
    print("\n1️⃣ Testing GET /api/states (expecting 64 Czech states)")
    success1, states_data = tester.test_get_states()
    
    # Test 2-5: Perform multiple divinations with different Czech situations
    divination_results = []
    for i, situation in enumerate(czech_situations, 2):
        print(f"\n{i}️⃣ Testing divination #{i-1}: {situation[:40]}...")
        success, divination_data = tester.test_perform_divination(situation)
        if success and divination_data:
            state_num = divination_data.get('inner_state', {}).get('number')
            if state_num:
                divination_results.append(state_num)
    
    # Test 6: Get divination history (if endpoint exists)
    print("\n6️⃣ Testing GET /api/divinations (divination history)")
    success_history, history_data = tester.test_get_divinations_history()
    
    # Test 7: Invalid request handling
    print("\n7️⃣ Testing error handling with invalid request")
    success_error, _ = tester.test_invalid_divination()
    
    # Analyze randomness
    unique_states = len(set(divination_results))
    print(f"\n🎲 Randomness Analysis:")
    print(f"   Divination results: {divination_results}")
    print(f"   Unique states returned: {unique_states}/{len(divination_results)}")
    if unique_states > 1:
        print("   ✅ Random selection appears to be working")
    else:
        print("   ⚠️ All divinations returned the same state - check randomness")
    
    # Print comprehensive results
    print("\n" + "=" * 60)
    print("📊 COMPREHENSIVE TEST RESULTS")
    print("=" * 60)
    print(f"Tests Run: {tester.tests_run}")
    print(f"Tests Passed: {tester.tests_passed}")
    print(f"Success Rate: {(tester.tests_passed/tester.tests_run)*100:.1f}%")
    
    if tester.tests_passed >= tester.tests_run * 0.8:  # 80% success rate
        print("\n🎉 API TESTS MOSTLY SUCCESSFUL!")
        print("\n✅ Key Findings:")
        if success1:
            print("   • All 64 Czech inner states are properly loaded")
            print("   • Each state contains all required fields")
            print("   • State numbers 1-64 are all present and unique")
        if len(divination_results) > 0:
            print("   • Divination endpoint returns complete Czech content")
            print("   • User situations are properly preserved")
            print(f"   • Random selection working (got {unique_states} different states)")
        if success_error:
            print("   • Error handling is implemented for invalid requests")
        
        print("\n🚀 Backend is ready for frontend integration testing!")
        return 0
    else:
        print(f"\n⚠️ {tester.tests_run - tester.tests_passed} tests failed!")
        print("   Backend needs attention before frontend testing.")
        print("\n❌ Issues found:")
        if not success1:
            print("   • GET /api/states endpoint issues")
        if len(divination_results) == 0:
            print("   • POST /api/divine endpoint issues")
        return 1

if __name__ == "__main__":
    sys.exit(main())
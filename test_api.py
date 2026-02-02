"""
API Testing Script
Run this to test your Flask API endpoints locally or after deployment
"""
import requests
import json
from datetime import datetime

# Configure your API URL
API_URL = "http://localhost:5000"  # Change to your deployed URL
# API_URL = "https://your-app.onrender.com"

def print_response(response, test_name):
    """Helper function to print test results"""
    print(f"\n{'='*60}")
    print(f"TEST: {test_name}")
    print(f"Status Code: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print('='*60)

def test_api():
    """Run all API tests"""
    print(f"\n🧪 Testing API at: {API_URL}")
    print(f"Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
    
    try:
        # Test 1: Home endpoint
        response = requests.get(f"{API_URL}/")
        print_response(response, "Home Endpoint")
        
        # Test 2: Health check
        response = requests.get(f"{API_URL}/health")
        print_response(response, "Health Check")
        
        # Test 3: Get all users
        response = requests.get(f"{API_URL}/api/users")
        print_response(response, "Get All Users")
        
        # Test 4: Create a new user
        new_user = {
            "name": "Test User",
            "email": f"test_{datetime.now().timestamp()}@example.com"
        }
        response = requests.post(f"{API_URL}/api/users", json=new_user)
        print_response(response, "Create New User")
        user_id = response.json().get('user', {}).get('id')
        
        # Test 5: Get specific user
        if user_id:
            response = requests.get(f"{API_URL}/api/users/{user_id}")
            print_response(response, f"Get User {user_id}")
        
        # Test 6: Get all tasks
        response = requests.get(f"{API_URL}/api/tasks")
        print_response(response, "Get All Tasks")
        
        # Test 7: Get completed tasks only
        response = requests.get(f"{API_URL}/api/tasks?completed=true")
        print_response(response, "Get Completed Tasks")
        
        # Test 8: Get high priority tasks
        response = requests.get(f"{API_URL}/api/tasks?priority=high")
        print_response(response, "Get High Priority Tasks")
        
        # Test 9: Create a new task
        new_task = {
            "title": f"Test Task {datetime.now().timestamp()}",
            "priority": "high",
            "completed": False
        }
        response = requests.post(f"{API_URL}/api/tasks", json=new_task)
        print_response(response, "Create New Task")
        task_id = response.json().get('task', {}).get('id')
        
        # Test 10: Update task
        if task_id:
            update_data = {"completed": True}
            response = requests.put(f"{API_URL}/api/tasks/{task_id}", json=update_data)
            print_response(response, f"Update Task {task_id}")
        
        # Test 11: Get statistics
        response = requests.get(f"{API_URL}/api/stats")
        print_response(response, "Get Statistics")
        
        # Test 12: Get analytics
        response = requests.get(f"{API_URL}/api/analytics")
        print_response(response, "Get Analytics")
        
        # Test 13: Export users
        response = requests.get(f"{API_URL}/api/export/users")
        print_response(response, "Export Users")
        
        # Test 14: Export tasks
        response = requests.get(f"{API_URL}/api/export/tasks")
        print_response(response, "Export Tasks")
        
        # Test 15: Delete task (cleanup)
        if task_id:
            response = requests.delete(f"{API_URL}/api/tasks/{task_id}")
            print_response(response, f"Delete Task {task_id}")
        
        # Test 16: Delete user (cleanup)
        if user_id:
            response = requests.delete(f"{API_URL}/api/users/{user_id}")
            print_response(response, f"Delete User {user_id}")
        
        print(f"\n✅ All tests completed!")
        print(f"End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
        
    except requests.exceptions.ConnectionError:
        print(f"\n❌ Error: Could not connect to {API_URL}")
        print("Make sure your API is running!")
        print("Start it with: python app.py")
    except Exception as e:
        print(f"\n❌ Error: {str(e)}")

if __name__ == "__main__":
    # Change this to your deployed URL when testing production
    # API_URL = "https://your-app.onrender.com"
    
    test_api()

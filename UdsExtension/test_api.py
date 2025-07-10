import requests
import json

# Test data for a submission that should result in multiple matches
test_data = {
    "patientInitials": "JD",
    "birthYearDigits": "80",
    "testType": "SCREEN",
    "substanceResults": {
        "MET": False,
        "MOP": False,
        "MTD": False,
        "OXY": False,
        "PCP": False,
        "THC": True,
        "AMP": True,
        "BAR": False,
        "BUP": False,
        "BZO": False,
        "COC": False,
        "MDMA": False
    }
}

# Submit the test
url = "http://localhost:5000/test-entry/submit"
headers = {"Content-Type": "application/json"}

try:
    response = requests.post(url, data=json.dumps(test_data), headers=headers)
    
    # Print the response
    print(f"Status Code: {response.status_code}")
    print("Response:")
    print(json.dumps(response.json(), indent=2))
    
except Exception as e:
    print(f"Error: {str(e)}")

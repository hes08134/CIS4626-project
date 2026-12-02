
import json
import csv
import requests
from pathlib import Path

# Configuration
BASE_DIR = Path(__file__).resolve().parent
TEST_CASES_FILE = BASE_DIR / "test_cases.json"
RESULTS_DIR = BASE_DIR / "results"
API_URL = "http://127.0.0.1:8000/generate"

METHODS = [
    "basic",
    "engineered",
    "multi_step"
]

# Create results directory
RESULTS_DIR.mkdir(exist_ok=True)

# Load test cases
with open(TEST_CASES_FILE, "r", encoding="utf-8") as file:
    test_cases = json.load(file)

# Load previous evaluation results
csv_file = RESULTS_DIR / "raw_results.csv"

results = []

if csv_file.exists():
    with open(csv_file, "r", encoding="utf-8") as file:
        results = list(csv.DictReader(file))

# Identify successful experiments
completed = {
    (result["case_id"], result["method"])
    for result in results
    if result["status"] == "success"
}

# Keep successful results only
results = [
    result for result in results
    if result["status"] == "success"
]

# Run evaluation
for test_case in test_cases:

    case_id = test_case["case_id"]

    for method in METHODS:
        # Skip successful experiments
        if (case_id, method) in completed:
            print(f"Skipping {case_id} - {method}")
            continue

        print(f"\nRunning {case_id} - {method}...")

        # Prepare API request
        payload = {
            "destination": test_case["destination"],
            "duration": test_case["duration"],
            "budget": test_case["budget"],
            "travelStyle": test_case["travelStyle"],
            "request": test_case["request"],
            "method": method
        }

        try:
            # Send request to backend
            response = requests.post(
                API_URL,
                json=payload,
                timeout=180
            )

            response.raise_for_status()
            data = response.json()

            # Save generated travel plan
            output_file = RESULTS_DIR / f"{case_id}_{method}.md"

            output_file.write_text(
                data["result"],
                encoding="utf-8"
            )

            # Store evaluation result
            results.append({
                "case_id": case_id,
                "destination": test_case["destination"],
                "duration": test_case["duration"],
                "budget": test_case["budget"],
                "travel_style": test_case["travelStyle"],
                "method": method,
                "response_time": data["response_time"],
                "output_file": output_file.name,
                "status": "success",
                "error": ""
            })

            print(f"Completed: {data['response_time']} seconds")

        except Exception as error:

            print(f"Failed: {error}")

            results.append({
                "case_id": case_id,
                "destination": test_case["destination"],
                "duration": test_case["duration"],
                "budget": test_case["budget"],
                "travel_style": test_case["travelStyle"],
                "method": method,
                "response_time": "",
                "output_file": "",
                "status": "failed",
                "error": str(error)
            })

        # Save results after each experiment
        csv_file = RESULTS_DIR / "raw_results.csv"

        with open(csv_file, "w", newline="", encoding="utf-8") as file:
            writer = csv.DictWriter(
                file,
                fieldnames=results[0].keys()
            )

            writer.writeheader()
            writer.writerows(results)

# Evaluation summary
successful = sum(
    result["status"] == "success"
    for result in results
)

print("\nEvaluation Completed!")
print(f"Total Experiments: {len(results)}")
print(f"Successful: {successful}")
print(f"Failed: {len(results) - successful}")
print(f"Results saved to: {RESULTS_DIR}")

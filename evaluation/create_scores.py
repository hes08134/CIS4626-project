
import csv
from pathlib import Path

# File paths
BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"

RAW_FILE = RESULTS_DIR / "raw_results.csv"
SCORES_FILE = RESULTS_DIR / "scores.csv"

# Load successful evaluation results
with open(RAW_FILE, "r", encoding="utf-8") as file:
    results = [
        row for row in csv.DictReader(file)
        if row["status"] == "success"
    ]

# Evaluation metrics
metrics = [
    "personalization",
    "budget_adherence",
    "completeness",
    "practicality",
    "readability"
]

# Prevent overwriting existing scores
if SCORES_FILE.exists():
    print("scores.csv already exists.")
else:
    with open(SCORES_FILE, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "case_id",
                "destination",
                "method",
                "response_time",
                *metrics,
                "notes"
            ]
        )

        writer.writeheader()

        for result in results:
            writer.writerow({
                "case_id": result["case_id"],
                "destination": result["destination"],
                "method": result["method"],
                "response_time": result["response_time"],
                **{metric: "" for metric in metrics},
                "notes": ""
            })

    print(f"Created scores.csv with {len(results)} experiments.")

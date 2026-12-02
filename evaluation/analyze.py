
import pandas as pd
import matplotlib.pyplot as plt
from pathlib import Path

# Configuration
BASE_DIR = Path(__file__).resolve().parent
RESULTS_DIR = BASE_DIR / "results"
SCORES_FILE = RESULTS_DIR / "scores.csv"

# Load evaluation results
df = pd.read_csv(SCORES_FILE)

# Evaluation metrics
metrics = [
    "personalization",
    "budget_adherence",
    "completeness",
    "practicality",
    "readability"
]

methods = [
    "basic",
    "engineered",
    "multi_step"
]

method_names = [
    "Basic Prompt",
    "Engineered Prompt",
    "Multi-Step"
]

# Validate evaluation scores
if df[metrics].isna().any().any():
    raise ValueError("Some evaluation scores are missing.")

if not df[metrics].isin([1, 2, 3, 4, 5]).all().all():
    raise ValueError("Evaluation scores must be between 1 and 5.")

# Calculate overall quality score
df["overall_quality"] = df[metrics].mean(axis=1)

# Calculate average performance by method
summary = df.groupby("method")[
    metrics + ["overall_quality", "response_time"]
].mean()

summary = summary.reindex(methods)

# Save summary results
summary.round(2).to_csv(
    RESULTS_DIR / "summary.csv"
)

# Print summary
print("\nEvaluation Summary")
print(summary.round(2).to_string())

# Graph 1: Average Response Time
plt.figure(figsize=(8, 5))

bars = plt.bar(
    method_names,
    summary["response_time"],
    color=["#64748b", "#3b82f6", "#10b981"]
)

plt.bar_label(bars, fmt="%.2f")
plt.title("Average Response Time by Prompting Method")
plt.ylabel("Response Time (seconds)")
plt.ylim(0, summary["response_time"].max() * 1.2)
plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "response_time.png",
    dpi=300
)

plt.close()

# Graph 2: Overall Quality Score
plt.figure(figsize=(8, 5))

bars = plt.bar(
    method_names,
    summary["overall_quality"],
    color=["#64748b", "#3b82f6", "#10b981"]
)

plt.bar_label(bars, fmt="%.2f")
plt.title("Overall Quality Score by Prompting Method")
plt.ylabel("Average Quality Score")
plt.ylim(0, 5.5)
plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "overall_quality.png",
    dpi=300
)

plt.close()

# Graph 3: Quality Metrics Comparison
metric_summary = summary[metrics].T

metric_summary.columns = method_names

metric_summary.index = [
    "Personalization",
    "Budget Adherence",
    "Completeness",
    "Practicality",
    "Readability"
]

ax = metric_summary.plot(
    kind="bar",
    figsize=(12, 6),
    color=["#64748b", "#3b82f6", "#10b981"]
)

plt.title("Quality Metrics by Prompting Method")
plt.ylabel("Average Score")
plt.xlabel("Evaluation Metrics")
plt.ylim(0, 5.5)
plt.xticks(rotation=15)
plt.legend(title="Prompting Method")

for container in ax.containers:
    ax.bar_label(container, fmt="%.2f", fontsize=8)

plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "quality_metrics.png",
    dpi=300
)

plt.close()

# Graph 4: Quality-Latency Trade-off
plt.figure(figsize=(8, 5))

for method, name in zip(methods, method_names):

    x = summary.loc[method, "response_time"]
    y = summary.loc[method, "overall_quality"]

    plt.scatter(x, y, s=120)

    plt.annotate(
        name,
        (x, y),
        xytext=(5, 8),
        textcoords="offset points"
    )

plt.title("Quality-Latency Trade-off")
plt.xlabel("Average Response Time (seconds)")
plt.ylabel("Overall Quality Score")
plt.xlim(0, summary["response_time"].max() * 1.35)
plt.ylim(0, 5.5)
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(
    RESULTS_DIR / "quality_latency.png",
    dpi=300
)

plt.close()

print("\nAnalysis Completed!")
print(f"Results saved to: {RESULTS_DIR}")

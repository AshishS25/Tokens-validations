"""
Results Analysis Script
Analyzes token comparison results and generates statistics
"""

import json
import os
import glob
from typing import Dict, Any, List
from datetime import datetime
import statistics


class ResultsAnalyzer:
    def __init__(self, results_dir: str = "results"):
        """
        Initialize results analyzer

        Args:
            results_dir: Directory containing results files
        """
        self.results_dir = results_dir
        self.results = []

    def load_results(self, pattern: str = "comparison_results_*.json") -> List[Dict[str, Any]]:
        """
        Load all results files matching pattern

        Args:
            pattern: Glob pattern for results files

        Returns:
            List of loaded results
        """
        results_files = glob.glob(os.path.join(self.results_dir, pattern))

        if not results_files:
            print(f"No results found in {self.results_dir}")
            return []

        print(f"Found {len(results_files)} results file(s)")

        all_results = []
        for filepath in sorted(results_files):
            print(f"Loading: {filepath}")
            with open(filepath, "r") as f:
                data = json.load(f)
                all_results.extend(data)

        self.results = all_results
        return all_results

    def extract_metrics(self) -> Dict[str, List[Any]]:
        """
        Extract metrics from all results

        Returns:
            Dictionary of metric lists
        """
        metrics = {
            "ollama_prompt_tokens": [],
            "ollama_completion_tokens": [],
            "ollama_total_tokens": [],
            "ollama_word_count": [],
            "together_prompt_tokens": [],
            "together_completion_tokens": [],
            "together_total_tokens": [],
            "together_word_count": [],
            "prompt_tokens_diff": [],
            "completion_tokens_diff": [],
            "total_tokens_diff": [],
            "prompt_tokens_diff_pct": [],
            "completion_tokens_diff_pct": [],
            "total_tokens_diff_pct": [],
        }

        for result in self.results:
            if "deviations" not in result:
                continue

            # Ollama metrics
            if "ollama" in result["results"]:
                ollama = result["results"]["ollama"]["metrics"]
                metrics["ollama_prompt_tokens"].append(ollama["prompt_tokens"])
                metrics["ollama_completion_tokens"].append(ollama["completion_tokens"])
                metrics["ollama_total_tokens"].append(ollama["total_tokens"])
                metrics["ollama_word_count"].append(ollama["word_count"])

            # Together.ai metrics
            if "together_ai" in result["results"]:
                together = result["results"]["together_ai"]["metrics"]
                metrics["together_prompt_tokens"].append(together["prompt_tokens"])
                metrics["together_completion_tokens"].append(together["completion_tokens"])
                metrics["together_total_tokens"].append(together["total_tokens"])
                metrics["together_word_count"].append(together["word_count"])

            # Deviations
            deviations = result["deviations"]
            for metric_type in ["prompt_tokens", "completion_tokens", "total_tokens"]:
                if metric_type in deviations:
                    metrics[f"{metric_type}_diff"].append(
                        deviations[metric_type]["absolute_difference"]
                    )
                    metrics[f"{metric_type}_diff_pct"].append(
                        deviations[metric_type]["percent_difference"]
                    )

        return metrics

    def calculate_statistics(self, metrics: Dict[str, List[Any]]) -> Dict[str, Any]:
        """
        Calculate statistics for metrics

        Args:
            metrics: Dictionary of metric lists

        Returns:
            Dictionary of statistics
        """
        stats = {}

        for name, values in metrics.items():
            if not values:
                continue

            stats[name] = {
                "count": len(values),
                "mean": round(statistics.mean(values), 2),
                "median": round(statistics.median(values), 2),
                "min": min(values),
                "max": max(values),
            }

            if len(values) > 1:
                stats[name]["stdev"] = round(statistics.stdev(values), 2)
            else:
                stats[name]["stdev"] = 0

        return stats

    def generate_summary(self) -> Dict[str, Any]:
        """
        Generate summary of analysis

        Returns:
            Summary dictionary
        """
        if not self.results:
            return {"error": "No results loaded"}

        metrics = self.extract_metrics()
        stats = self.calculate_statistics(metrics)

        summary = {
            "total_runs": len(self.results),
            "timestamp": datetime.now().isoformat(),
            "statistics": stats,
            "findings": []
        }

        # Analyze findings
        if "total_tokens_diff_pct" in stats:
            avg_diff = stats["total_tokens_diff_pct"]["mean"]
            if avg_diff > 0:
                summary["findings"].append(
                    f"Together.ai reports {avg_diff:.2f}% MORE tokens than Ollama on average"
                )
            elif avg_diff < 0:
                summary["findings"].append(
                    f"Together.ai reports {abs(avg_diff):.2f}% FEWER tokens than Ollama on average"
                )

            max_diff = stats["total_tokens_diff_pct"]["max"]
            min_diff = stats["total_tokens_diff_pct"]["min"]
            summary["findings"].append(
                f"Token difference range: {min_diff:.2f}% to {max_diff:.2f}%"
            )

        if "together_total_tokens" in stats and "ollama_total_tokens" in stats:
            together_avg = stats["together_total_tokens"]["mean"]
            ollama_avg = stats["ollama_total_tokens"]["mean"]
            if together_avg > ollama_avg:
                summary["findings"].append(
                    "Together.ai consistently reports higher token counts than ground truth"
                )

        return summary

    def print_summary(self, summary: Dict[str, Any]):
        """Print formatted summary"""
        print("\n" + "="*60)
        print("ANALYSIS SUMMARY")
        print("="*60)

        print(f"\nTotal runs analyzed: {summary['total_runs']}")
        print(f"Analysis timestamp: {summary['timestamp']}")

        print("\n" + "-"*60)
        print("KEY FINDINGS")
        print("-"*60)
        for finding in summary.get("findings", []):
            print(f"  • {finding}")

        print("\n" + "-"*60)
        print("DETAILED STATISTICS")
        print("-"*60)

        # Organize stats by category
        categories = {
            "Ollama (Ground Truth)": [
                "ollama_prompt_tokens", "ollama_completion_tokens",
                "ollama_total_tokens", "ollama_word_count"
            ],
            "Together.ai": [
                "together_prompt_tokens", "together_completion_tokens",
                "together_total_tokens", "together_word_count"
            ],
            "Absolute Differences": [
                "prompt_tokens_diff", "completion_tokens_diff", "total_tokens_diff"
            ],
            "Percentage Differences": [
                "prompt_tokens_diff_pct", "completion_tokens_diff_pct", "total_tokens_diff_pct"
            ]
        }

        stats = summary.get("statistics", {})

        for category, metrics in categories.items():
            print(f"\n{category}:")
            for metric in metrics:
                if metric in stats:
                    s = stats[metric]
                    metric_name = metric.replace("_", " ").title()
                    print(f"\n  {metric_name}:")
                    print(f"    Mean:   {s['mean']}")
                    print(f"    Median: {s['median']}")
                    print(f"    Min:    {s['min']}")
                    print(f"    Max:    {s['max']}")
                    print(f"    StdDev: {s['stdev']}")

    def save_summary(self, summary: Dict[str, Any], filename: str = "analysis_summary.json"):
        """Save summary to file"""
        filepath = os.path.join(self.results_dir, filename)
        with open(filepath, "w") as f:
            json.dump(summary, f, indent=2)
        print(f"\n✓ Summary saved to: {filepath}")

    def export_csv(self, filename: str = "metrics_export.csv"):
        """Export metrics to CSV for further analysis"""
        import csv

        filepath = os.path.join(self.results_dir, filename)

        if not self.results:
            print("No results to export")
            return

        # Define CSV columns
        columns = [
            "run_number", "timestamp",
            "ollama_prompt_tokens", "ollama_completion_tokens", "ollama_total_tokens", "ollama_word_count",
            "together_prompt_tokens", "together_completion_tokens", "together_total_tokens", "together_word_count",
            "prompt_tokens_diff", "completion_tokens_diff", "total_tokens_diff",
            "prompt_tokens_diff_pct", "completion_tokens_diff_pct", "total_tokens_diff_pct"
        ]

        with open(filepath, "w", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=columns)
            writer.writeheader()

            for result in self.results:
                if "deviations" not in result:
                    continue

                row = {
                    "run_number": result.get("run_number", ""),
                    "timestamp": result.get("timestamp", ""),
                }

                # Ollama metrics
                if "ollama" in result["results"]:
                    ollama = result["results"]["ollama"]["metrics"]
                    row.update({
                        "ollama_prompt_tokens": ollama["prompt_tokens"],
                        "ollama_completion_tokens": ollama["completion_tokens"],
                        "ollama_total_tokens": ollama["total_tokens"],
                        "ollama_word_count": ollama["word_count"],
                    })

                # Together.ai metrics
                if "together_ai" in result["results"]:
                    together = result["results"]["together_ai"]["metrics"]
                    row.update({
                        "together_prompt_tokens": together["prompt_tokens"],
                        "together_completion_tokens": together["completion_tokens"],
                        "together_total_tokens": together["total_tokens"],
                        "together_word_count": together["word_count"],
                    })

                # Deviations
                deviations = result["deviations"]
                for metric_type in ["prompt_tokens", "completion_tokens", "total_tokens"]:
                    if metric_type in deviations:
                        row[f"{metric_type}_diff"] = deviations[metric_type]["absolute_difference"]
                        row[f"{metric_type}_diff_pct"] = deviations[metric_type]["percent_difference"]

                writer.writerow(row)

        print(f"✓ CSV exported to: {filepath}")


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Analyze token comparison results")
    parser.add_argument(
        "--results-dir",
        type=str,
        default="results",
        help="Directory containing results (default: results)"
    )
    parser.add_argument(
        "--export-csv",
        action="store_true",
        help="Export metrics to CSV"
    )

    args = parser.parse_args()

    analyzer = ResultsAnalyzer(results_dir=args.results_dir)

    # Load results
    results = analyzer.load_results()

    if not results:
        print("No results found to analyze")
        return

    # Generate and print summary
    summary = analyzer.generate_summary()
    analyzer.print_summary(summary)
    analyzer.save_summary(summary)

    # Export CSV if requested
    if args.export_csv:
        analyzer.export_csv()


if __name__ == "__main__":
    main()

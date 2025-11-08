"""
Visualization Script
Creates plots to visualize token deviations across providers
"""

import json
import os
import glob
from typing import Dict, Any, List
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import numpy as np
from datetime import datetime


class DeviationVisualizer:
    def __init__(self, results_dir: str = "results", output_dir: str = "plots"):
        """
        Initialize deviation visualizer

        Args:
            results_dir: Directory containing results files
            output_dir: Directory to save plots
        """
        self.results_dir = results_dir
        self.output_dir = output_dir
        self.results = []

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Set style
        plt.style.use('seaborn-v0_8-darkgrid')

    def load_results(self, pattern: str = "comparison_results_*.json") -> List[Dict[str, Any]]:
        """Load all results files"""
        results_files = glob.glob(os.path.join(self.results_dir, pattern))

        if not results_files:
            print(f"No results found in {self.results_dir}")
            return []

        all_results = []
        for filepath in sorted(results_files):
            with open(filepath, "r") as f:
                data = json.load(f)
                all_results.extend(data)

        self.results = all_results
        print(f"Loaded {len(all_results)} result(s)")
        return all_results

    def plot_token_comparison(self):
        """Plot side-by-side comparison of token counts"""
        if not self.results:
            print("No results to plot")
            return

        # Extract data
        run_numbers = []
        ollama_prompt = []
        ollama_completion = []
        ollama_total = []
        together_prompt = []
        together_completion = []
        together_total = []

        for result in self.results:
            if "deviations" not in result:
                continue

            run_numbers.append(result.get("run_number", len(run_numbers) + 1))

            if "ollama" in result["results"]:
                ollama = result["results"]["ollama"]["metrics"]
                ollama_prompt.append(ollama["prompt_tokens"])
                ollama_completion.append(ollama["completion_tokens"])
                ollama_total.append(ollama["total_tokens"])

            if "together_ai" in result["results"]:
                together = result["results"]["together_ai"]["metrics"]
                together_prompt.append(together["prompt_tokens"])
                together_completion.append(together["completion_tokens"])
                together_total.append(together["total_tokens"])

        # Create figure with subplots
        fig, axes = plt.subplots(2, 2, figsize=(14, 10))
        fig.suptitle('Token Count Comparison: Ollama vs Together.ai', fontsize=16, fontweight='bold')

        x = np.arange(len(run_numbers))
        width = 0.35

        # Plot 1: Prompt Tokens
        ax1 = axes[0, 0]
        ax1.bar(x - width/2, ollama_prompt, width, label='Ollama (Ground Truth)', color='#2E86AB')
        ax1.bar(x + width/2, together_prompt, width, label='Together.ai', color='#A23B72')
        ax1.set_xlabel('Run Number')
        ax1.set_ylabel('Token Count')
        ax1.set_title('Prompt Tokens')
        ax1.set_xticks(x)
        ax1.set_xticklabels(run_numbers)
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        # Plot 2: Completion Tokens
        ax2 = axes[0, 1]
        ax2.bar(x - width/2, ollama_completion, width, label='Ollama (Ground Truth)', color='#2E86AB')
        ax2.bar(x + width/2, together_completion, width, label='Together.ai', color='#A23B72')
        ax2.set_xlabel('Run Number')
        ax2.set_ylabel('Token Count')
        ax2.set_title('Completion Tokens')
        ax2.set_xticks(x)
        ax2.set_xticklabels(run_numbers)
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        # Plot 3: Total Tokens
        ax3 = axes[1, 0]
        ax3.bar(x - width/2, ollama_total, width, label='Ollama (Ground Truth)', color='#2E86AB')
        ax3.bar(x + width/2, together_total, width, label='Together.ai', color='#A23B72')
        ax3.set_xlabel('Run Number')
        ax3.set_ylabel('Token Count')
        ax3.set_title('Total Tokens')
        ax3.set_xticks(x)
        ax3.set_xticklabels(run_numbers)
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        # Plot 4: Summary statistics
        ax4 = axes[1, 1]
        categories = ['Prompt', 'Completion', 'Total']
        ollama_means = [
            np.mean(ollama_prompt),
            np.mean(ollama_completion),
            np.mean(ollama_total)
        ]
        together_means = [
            np.mean(together_prompt),
            np.mean(together_completion),
            np.mean(together_total)
        ]

        x_cat = np.arange(len(categories))
        ax4.bar(x_cat - width/2, ollama_means, width, label='Ollama (Ground Truth)', color='#2E86AB')
        ax4.bar(x_cat + width/2, together_means, width, label='Together.ai', color='#A23B72')
        ax4.set_ylabel('Average Token Count')
        ax4.set_title('Average Token Counts')
        ax4.set_xticks(x_cat)
        ax4.set_xticklabels(categories)
        ax4.legend()
        ax4.grid(True, alpha=0.3)

        plt.tight_layout()
        filepath = os.path.join(self.output_dir, "token_comparison.png")
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")
        plt.close()

    def plot_deviation_trends(self):
        """Plot deviation trends over multiple runs"""
        if not self.results:
            print("No results to plot")
            return

        # Extract deviation data
        run_numbers = []
        prompt_diff = []
        completion_diff = []
        total_diff = []
        prompt_diff_pct = []
        completion_diff_pct = []
        total_diff_pct = []

        for result in self.results:
            if "deviations" not in result:
                continue

            run_numbers.append(result.get("run_number", len(run_numbers) + 1))
            dev = result["deviations"]

            prompt_diff.append(dev["prompt_tokens"]["absolute_difference"])
            completion_diff.append(dev["completion_tokens"]["absolute_difference"])
            total_diff.append(dev["total_tokens"]["absolute_difference"])

            prompt_diff_pct.append(dev["prompt_tokens"]["percent_difference"])
            completion_diff_pct.append(dev["completion_tokens"]["percent_difference"])
            total_diff_pct.append(dev["total_tokens"]["percent_difference"])

        # Create figure
        fig, axes = plt.subplots(2, 1, figsize=(12, 10))
        fig.suptitle('Token Deviation Trends: Together.ai vs Ollama (Ground Truth)',
                     fontsize=16, fontweight='bold')

        # Plot 1: Absolute differences
        ax1 = axes[0]
        ax1.plot(run_numbers, prompt_diff, marker='o', label='Prompt Tokens', linewidth=2, markersize=8)
        ax1.plot(run_numbers, completion_diff, marker='s', label='Completion Tokens', linewidth=2, markersize=8)
        ax1.plot(run_numbers, total_diff, marker='^', label='Total Tokens', linewidth=2, markersize=8)
        ax1.axhline(y=0, color='red', linestyle='--', alpha=0.5, label='Ground Truth')
        ax1.set_xlabel('Run Number', fontsize=12)
        ax1.set_ylabel('Absolute Difference (tokens)', fontsize=12)
        ax1.set_title('Absolute Token Differences', fontsize=14)
        ax1.legend(loc='best')
        ax1.grid(True, alpha=0.3)
        ax1.set_xticks(run_numbers)

        # Add shading for positive/negative areas
        ax1.fill_between(run_numbers, 0, max(max(prompt_diff), max(completion_diff), max(total_diff)),
                          alpha=0.1, color='red', label='Higher than Ground Truth')
        ax1.fill_between(run_numbers, min(min(prompt_diff), min(completion_diff), min(total_diff)), 0,
                          alpha=0.1, color='green', label='Lower than Ground Truth')

        # Plot 2: Percentage differences
        ax2 = axes[1]
        ax2.plot(run_numbers, prompt_diff_pct, marker='o', label='Prompt Tokens', linewidth=2, markersize=8)
        ax2.plot(run_numbers, completion_diff_pct, marker='s', label='Completion Tokens', linewidth=2, markersize=8)
        ax2.plot(run_numbers, total_diff_pct, marker='^', label='Total Tokens', linewidth=2, markersize=8)
        ax2.axhline(y=0, color='red', linestyle='--', alpha=0.5, label='Ground Truth')
        ax2.set_xlabel('Run Number', fontsize=12)
        ax2.set_ylabel('Percentage Difference (%)', fontsize=12)
        ax2.set_title('Percentage Token Differences', fontsize=14)
        ax2.legend(loc='best')
        ax2.grid(True, alpha=0.3)
        ax2.set_xticks(run_numbers)

        plt.tight_layout()
        filepath = os.path.join(self.output_dir, "deviation_trends.png")
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")
        plt.close()

    def plot_distribution(self):
        """Plot distribution of deviations"""
        if not self.results:
            print("No results to plot")
            return

        # Extract all deviation percentages
        prompt_diff_pct = []
        completion_diff_pct = []
        total_diff_pct = []

        for result in self.results:
            if "deviations" not in result:
                continue

            dev = result["deviations"]
            prompt_diff_pct.append(dev["prompt_tokens"]["percent_difference"])
            completion_diff_pct.append(dev["completion_tokens"]["percent_difference"])
            total_diff_pct.append(dev["total_tokens"]["percent_difference"])

        # Create figure
        fig, axes = plt.subplots(1, 3, figsize=(15, 5))
        fig.suptitle('Distribution of Token Deviations (%)', fontsize=16, fontweight='bold')

        # Plot histograms
        bins = 20

        ax1 = axes[0]
        ax1.hist(prompt_diff_pct, bins=bins, color='#2E86AB', alpha=0.7, edgecolor='black')
        ax1.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Ground Truth')
        ax1.axvline(x=np.mean(prompt_diff_pct), color='green', linestyle='--', linewidth=2, label='Mean')
        ax1.set_xlabel('Percentage Difference (%)')
        ax1.set_ylabel('Frequency')
        ax1.set_title('Prompt Tokens')
        ax1.legend()
        ax1.grid(True, alpha=0.3)

        ax2 = axes[1]
        ax2.hist(completion_diff_pct, bins=bins, color='#A23B72', alpha=0.7, edgecolor='black')
        ax2.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Ground Truth')
        ax2.axvline(x=np.mean(completion_diff_pct), color='green', linestyle='--', linewidth=2, label='Mean')
        ax2.set_xlabel('Percentage Difference (%)')
        ax2.set_ylabel('Frequency')
        ax2.set_title('Completion Tokens')
        ax2.legend()
        ax2.grid(True, alpha=0.3)

        ax3 = axes[2]
        ax3.hist(total_diff_pct, bins=bins, color='#F18F01', alpha=0.7, edgecolor='black')
        ax3.axvline(x=0, color='red', linestyle='--', linewidth=2, label='Ground Truth')
        ax3.axvline(x=np.mean(total_diff_pct), color='green', linestyle='--', linewidth=2, label='Mean')
        ax3.set_xlabel('Percentage Difference (%)')
        ax3.set_ylabel('Frequency')
        ax3.set_title('Total Tokens')
        ax3.legend()
        ax3.grid(True, alpha=0.3)

        plt.tight_layout()
        filepath = os.path.join(self.output_dir, "deviation_distribution.png")
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")
        plt.close()

    def plot_word_count_vs_tokens(self):
        """Plot word count vs token count correlation"""
        if not self.results:
            print("No results to plot")
            return

        # Extract data
        ollama_words = []
        ollama_tokens = []
        together_words = []
        together_tokens = []

        for result in self.results:
            if "ollama" in result.get("results", {}):
                ollama = result["results"]["ollama"]["metrics"]
                ollama_words.append(ollama["word_count"])
                ollama_tokens.append(ollama["completion_tokens"])

            if "together_ai" in result.get("results", {}):
                together = result["results"]["together_ai"]["metrics"]
                together_words.append(together["word_count"])
                together_tokens.append(together["completion_tokens"])

        # Create figure
        fig, ax = plt.subplots(figsize=(10, 6))
        fig.suptitle('Word Count vs Token Count', fontsize=16, fontweight='bold')

        ax.scatter(ollama_words, ollama_tokens, s=100, alpha=0.6,
                   label='Ollama (Ground Truth)', color='#2E86AB', marker='o')
        ax.scatter(together_words, together_tokens, s=100, alpha=0.6,
                   label='Together.ai', color='#A23B72', marker='s')

        # Add trend lines
        if ollama_words:
            z1 = np.polyfit(ollama_words, ollama_tokens, 1)
            p1 = np.poly1d(z1)
            ax.plot(ollama_words, p1(ollama_words), "--", color='#2E86AB', alpha=0.8)

        if together_words:
            z2 = np.polyfit(together_words, together_tokens, 1)
            p2 = np.poly1d(z2)
            ax.plot(together_words, p2(together_words), "--", color='#A23B72', alpha=0.8)

        ax.set_xlabel('Word Count', fontsize=12)
        ax.set_ylabel('Completion Token Count', fontsize=12)
        ax.legend()
        ax.grid(True, alpha=0.3)

        plt.tight_layout()
        filepath = os.path.join(self.output_dir, "word_count_vs_tokens.png")
        plt.savefig(filepath, dpi=300, bbox_inches='tight')
        print(f"✓ Saved: {filepath}")
        plt.close()

    def generate_all_plots(self):
        """Generate all visualization plots"""
        print("\n" + "="*60)
        print("GENERATING VISUALIZATIONS")
        print("="*60)

        self.plot_token_comparison()
        self.plot_deviation_trends()
        self.plot_distribution()
        self.plot_word_count_vs_tokens()

        print("\n" + "="*60)
        print(f"All plots saved to: {self.output_dir}/")
        print("="*60)


def main():
    import argparse

    parser = argparse.ArgumentParser(description="Visualize token deviation data")
    parser.add_argument(
        "--results-dir",
        type=str,
        default="results",
        help="Directory containing results (default: results)"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="plots",
        help="Directory to save plots (default: plots)"
    )

    args = parser.parse_args()

    visualizer = DeviationVisualizer(
        results_dir=args.results_dir,
        output_dir=args.output_dir
    )

    # Load results
    results = visualizer.load_results()

    if not results:
        print("No results found to visualize")
        return

    # Generate all plots
    visualizer.generate_all_plots()


if __name__ == "__main__":
    main()

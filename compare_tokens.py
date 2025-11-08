"""
Token Comparison Script
Compares token metrics across Ollama, Together.ai, and Langfuse
Generates a ~600 word response and tracks token deviations
"""

import json
import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional
import argparse

from ollama_client import OllamaClient
from together_client import TogetherClient
from langfuse_tracker import LangfuseTracker, LangfuseWrapper


# Prompt designed to generate approximately 600 words
PROMPT_600_WORDS = """Write a comprehensive essay about the impact of artificial intelligence on modern society.
Discuss the following aspects in detail:

1. How AI is transforming various industries such as healthcare, finance, education, and transportation
2. The ethical considerations and challenges associated with AI development and deployment
3. The potential benefits of AI in solving global problems like climate change and disease
4. The concerns about job displacement and the changing nature of work
5. The importance of responsible AI development and governance
6. Future predictions for AI technology and its integration into daily life

Please provide detailed explanations with examples for each point. Aim for a thorough, well-structured response
that covers all these aspects comprehensively."""


class TokenComparison:
    def __init__(
        self,
        use_langfuse: bool = True,
        output_dir: str = "results"
    ):
        """
        Initialize token comparison system

        Args:
            use_langfuse: Whether to track with Langfuse
            output_dir: Directory to save results
        """
        self.use_langfuse = use_langfuse
        self.output_dir = output_dir
        self.results = []

        # Create output directory
        os.makedirs(output_dir, exist_ok=True)

        # Initialize clients
        self.ollama_client = OllamaClient()

        try:
            self.together_client = TogetherClient()
        except ValueError as e:
            print(f"Warning: Together.ai client not initialized: {e}")
            self.together_client = None

        # Initialize Langfuse if enabled
        self.langfuse_tracker = None
        self.langfuse_wrapper = None
        if use_langfuse:
            try:
                self.langfuse_tracker = LangfuseTracker()
                self.langfuse_wrapper = LangfuseWrapper(self.langfuse_tracker)
                print("Langfuse tracking enabled")
            except ValueError as e:
                print(f"Warning: Langfuse not initialized: {e}")
                self.use_langfuse = False

    def run_ollama_test(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Run test with Ollama"""
        print("\n" + "="*60)
        print("Running Ollama Test (Ground Truth)")
        print("="*60)

        if not self.ollama_client.check_availability():
            print("Error: Ollama is not available")
            return None

        if self.use_langfuse and self.langfuse_wrapper:
            result = self.langfuse_wrapper.tracked_generation(
                client=self.ollama_client,
                prompt=prompt,
                provider="ollama"
            )
        else:
            result = self.ollama_client.generate(prompt)

        if "error" in result:
            print(f"Error: {result['error']}")
            return None

        print(f"✓ Response generated: {len(result['response'])} characters")
        print(f"✓ Word count: {result['metrics']['word_count']}")
        print(f"✓ Prompt tokens: {result['metrics']['prompt_tokens']}")
        print(f"✓ Completion tokens: {result['metrics']['completion_tokens']}")
        print(f"✓ Total tokens: {result['metrics']['total_tokens']}")

        return result

    def run_together_test(self, prompt: str) -> Optional[Dict[str, Any]]:
        """Run test with Together.ai"""
        print("\n" + "="*60)
        print("Running Together.ai Test")
        print("="*60)

        if not self.together_client:
            print("Error: Together.ai client not initialized")
            return None

        if not self.together_client.check_availability():
            print("Error: Together.ai is not available")
            return None

        if self.use_langfuse and self.langfuse_wrapper:
            result = self.langfuse_wrapper.tracked_generation(
                client=self.together_client,
                prompt=prompt,
                provider="together_ai"
            )
        else:
            result = self.together_client.generate(prompt)

        if "error" in result:
            print(f"Error: {result['error']}")
            return None

        print(f"✓ Response generated: {len(result['response'])} characters")
        print(f"✓ Word count: {result['metrics']['word_count']}")
        print(f"✓ Prompt tokens: {result['metrics']['prompt_tokens']}")
        print(f"✓ Completion tokens: {result['metrics']['completion_tokens']}")
        print(f"✓ Total tokens: {result['metrics']['total_tokens']}")

        return result

    def calculate_deviations(
        self,
        ground_truth: Dict[str, Any],
        comparison: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Calculate token deviations from ground truth

        Args:
            ground_truth: Ollama results (ground truth)
            comparison: Results to compare (Together.ai)

        Returns:
            Dictionary with deviation metrics
        """
        gt_metrics = ground_truth["metrics"]
        comp_metrics = comparison["metrics"]

        deviations = {}

        for key in ["prompt_tokens", "completion_tokens", "total_tokens"]:
            gt_value = gt_metrics.get(key, 0)
            comp_value = comp_metrics.get(key, 0)

            diff = comp_value - gt_value
            percent_diff = (diff / gt_value * 100) if gt_value > 0 else 0

            deviations[key] = {
                "ground_truth": gt_value,
                "comparison": comp_value,
                "absolute_difference": diff,
                "percent_difference": round(percent_diff, 2),
                "higher_than_ground_truth": comp_value > gt_value
            }

        return deviations

    def run_comparison(self, prompt: str = None, num_runs: int = 1) -> List[Dict[str, Any]]:
        """
        Run full comparison across all providers

        Args:
            prompt: Custom prompt (uses default if None)
            num_runs: Number of test runs to perform

        Returns:
            List of comparison results
        """
        if prompt is None:
            prompt = PROMPT_600_WORDS

        all_results = []

        for run_idx in range(num_runs):
            print(f"\n{'#'*60}")
            print(f"RUN {run_idx + 1} of {num_runs}")
            print(f"{'#'*60}")

            run_data = {
                "run_number": run_idx + 1,
                "timestamp": datetime.now().isoformat(),
                "prompt": prompt,
                "results": {}
            }

            # Run Ollama (ground truth)
            ollama_result = self.run_ollama_test(prompt)
            if ollama_result:
                run_data["results"]["ollama"] = ollama_result

            # Small delay between calls
            time.sleep(2)

            # Run Together.ai
            together_result = self.run_together_test(prompt)
            if together_result:
                run_data["results"]["together_ai"] = together_result

            # Calculate deviations
            if ollama_result and together_result:
                print("\n" + "="*60)
                print("DEVIATION ANALYSIS")
                print("="*60)

                deviations = self.calculate_deviations(ollama_result, together_result)
                run_data["deviations"] = deviations

                for metric, data in deviations.items():
                    print(f"\n{metric}:")
                    print(f"  Ground Truth (Ollama): {data['ground_truth']}")
                    print(f"  Together.ai: {data['comparison']}")
                    print(f"  Difference: {data['absolute_difference']:+d} ({data['percent_difference']:+.2f}%)")
                    if data['higher_than_ground_truth']:
                        print(f"  ⚠️  Together.ai reports HIGHER token count")
                    else:
                        print(f"  ✓ Together.ai reports LOWER token count")

            all_results.append(run_data)

            # Save individual run
            self.save_result(run_data, f"run_{run_idx + 1}")

        # Save aggregated results
        self.save_results(all_results)

        return all_results

    def save_result(self, result: Dict[str, Any], filename: str):
        """Save a single result to JSON file"""
        filepath = os.path.join(self.output_dir, f"{filename}.json")
        with open(filepath, "w") as f:
            json.dump(result, f, indent=2)
        print(f"\n✓ Results saved to: {filepath}")

    def save_results(self, results: List[Dict[str, Any]]):
        """Save all results to JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filepath = os.path.join(self.output_dir, f"comparison_results_{timestamp}.json")

        with open(filepath, "w") as f:
            json.dump(results, f, indent=2)

        print(f"\n✓ All results saved to: {filepath}")

    def close(self):
        """Clean up resources"""
        if self.langfuse_tracker:
            self.langfuse_tracker.close()


def main():
    parser = argparse.ArgumentParser(description="Compare token metrics across AI providers")
    parser.add_argument(
        "--prompt",
        type=str,
        help="Custom prompt (default: 600-word essay prompt)"
    )
    parser.add_argument(
        "--runs",
        type=int,
        default=1,
        help="Number of test runs (default: 1)"
    )
    parser.add_argument(
        "--no-langfuse",
        action="store_true",
        help="Disable Langfuse tracking"
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default="results",
        help="Output directory for results (default: results)"
    )

    args = parser.parse_args()

    # Initialize comparison
    comparison = TokenComparison(
        use_langfuse=not args.no_langfuse,
        output_dir=args.output_dir
    )

    try:
        # Run comparison
        results = comparison.run_comparison(
            prompt=args.prompt,
            num_runs=args.runs
        )

        print("\n" + "="*60)
        print("COMPARISON COMPLETE")
        print("="*60)
        print(f"Total runs: {len(results)}")
        print(f"Results saved to: {args.output_dir}/")
        print("\nNext steps:")
        print("1. Review the JSON results files")
        print("2. Run 'python visualize_deviations.py' to create plots")
        if not args.no_langfuse:
            print("3. Check Langfuse dashboard for detailed traces")

    finally:
        comparison.close()


if __name__ == "__main__":
    main()

"""
Ollama API Client for Token Tracking
Handles local Ollama API calls and token counting for llama2:7b model
"""

import requests
import json
import time
from typing import Dict, Any, Optional


class OllamaClient:
    def __init__(self, base_url: str = "http://localhost:11434"):
        """
        Initialize Ollama client

        Args:
            base_url: Base URL for Ollama API (default: localhost:11434)
        """
        self.base_url = base_url
        self.model = "llama2:7b"

    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text using tiktoken approximation
        This is an approximation - actual token count may vary by model
        """
        # Rough approximation: ~4 chars per token for English text
        # This can be refined with actual tokenizer
        return len(text) // 4

    def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Generate text using Ollama API and track tokens

        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Dictionary containing response, tokens, and timing info
        """
        url = f"{self.base_url}/api/generate"

        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
            }
        }

        if max_tokens:
            payload["options"]["num_predict"] = max_tokens

        start_time = time.time()

        try:
            response = requests.post(url, json=payload, timeout=300)
            response.raise_for_status()

            end_time = time.time()
            result = response.json()

            # Extract response text
            generated_text = result.get("response", "")

            # Get token metrics from Ollama response
            prompt_tokens = result.get("prompt_eval_count", 0)
            completion_tokens = result.get("eval_count", 0)
            total_tokens = prompt_tokens + completion_tokens

            # Calculate word count
            word_count = len(generated_text.split())

            return {
                "provider": "ollama",
                "model": self.model,
                "prompt": prompt,
                "response": generated_text,
                "metrics": {
                    "prompt_tokens": prompt_tokens,
                    "completion_tokens": completion_tokens,
                    "total_tokens": total_tokens,
                    "word_count": word_count,
                },
                "timing": {
                    "total_duration_ms": result.get("total_duration", 0) / 1_000_000,
                    "load_duration_ms": result.get("load_duration", 0) / 1_000_000,
                    "prompt_eval_duration_ms": result.get("prompt_eval_duration", 0) / 1_000_000,
                    "eval_duration_ms": result.get("eval_duration", 0) / 1_000_000,
                    "request_time": end_time - start_time,
                },
                "raw_response": result
            }

        except requests.exceptions.RequestException as e:
            return {
                "provider": "ollama",
                "model": self.model,
                "error": str(e),
                "metrics": None
            }

    def check_availability(self) -> bool:
        """Check if Ollama is running and model is available"""
        try:
            # Check if Ollama is running
            response = requests.get(f"{self.base_url}/api/tags", timeout=5)
            response.raise_for_status()

            # Check if llama2:7b is available
            models = response.json().get("models", [])
            model_names = [m.get("name", "") for m in models]

            return any("llama2:7b" in name for name in model_names)

        except requests.exceptions.RequestException:
            return False


if __name__ == "__main__":
    # Test the client
    client = OllamaClient()

    if not client.check_availability():
        print("Error: Ollama is not running or llama2:7b model is not available")
        print("Please ensure Ollama is running and llama2:7b is pulled:")
        print("  ollama pull llama2:7b")
        exit(1)

    print("Testing Ollama client...")
    test_prompt = "Write a short paragraph about artificial intelligence."
    result = client.generate(test_prompt)

    if "error" in result:
        print(f"Error: {result['error']}")
    else:
        print(f"Response: {result['response'][:100]}...")
        print(f"Metrics: {result['metrics']}")

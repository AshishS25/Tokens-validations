"""
Together.ai API Client for Token Tracking
Handles Together.ai API calls and token counting for llama2:7b model
"""

import os
import time
from typing import Dict, Any, Optional
import requests


class TogetherClient:
    def __init__(self, api_key: Optional[str] = None):
        """
        Initialize Together.ai client

        Args:
            api_key: Together.ai API key (or set TOGETHER_API_KEY env var)
        """
        self.api_key = api_key or os.getenv("TOGETHER_API_KEY")
        if not self.api_key:
            raise ValueError(
                "Together.ai API key required. Set TOGETHER_API_KEY environment variable "
                "or pass api_key parameter"
            )

        self.base_url = "https://api.together.xyz/v1"
        # Together.ai model identifier for Llama 2 7B
        self.model = "meta-llama/Llama-2-7b-chat-hf"

    def generate(
        self,
        prompt: str,
        max_tokens: Optional[int] = None,
        temperature: float = 0.7
    ) -> Dict[str, Any]:
        """
        Generate text using Together.ai API and track tokens

        Args:
            prompt: Input prompt
            max_tokens: Maximum tokens to generate
            temperature: Sampling temperature

        Returns:
            Dictionary containing response, tokens, and timing info
        """
        url = f"{self.base_url}/chat/completions"

        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json"
        }

        # Format as chat completion
        messages = [
            {"role": "user", "content": prompt}
        ]

        payload = {
            "model": self.model,
            "messages": messages,
            "temperature": temperature,
        }

        if max_tokens:
            payload["max_tokens"] = max_tokens

        start_time = time.time()

        try:
            response = requests.post(url, json=payload, headers=headers, timeout=300)
            response.raise_for_status()

            end_time = time.time()
            result = response.json()

            # Extract response
            choice = result.get("choices", [{}])[0]
            message = choice.get("message", {})
            generated_text = message.get("content", "")

            # Get token usage from Together.ai
            usage = result.get("usage", {})
            prompt_tokens = usage.get("prompt_tokens", 0)
            completion_tokens = usage.get("completion_tokens", 0)
            total_tokens = usage.get("total_tokens", 0)

            # Calculate word count
            word_count = len(generated_text.split())

            return {
                "provider": "together_ai",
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
                    "request_time": end_time - start_time,
                },
                "raw_response": result
            }

        except requests.exceptions.RequestException as e:
            return {
                "provider": "together_ai",
                "model": self.model,
                "error": str(e),
                "metrics": None
            }

    def check_availability(self) -> bool:
        """Check if Together.ai API is accessible"""
        try:
            url = f"{self.base_url}/models"
            headers = {
                "Authorization": f"Bearer {self.api_key}",
            }
            response = requests.get(url, headers=headers, timeout=10)
            return response.status_code == 200

        except requests.exceptions.RequestException:
            return False


if __name__ == "__main__":
    # Test the client
    try:
        client = TogetherClient()

        if not client.check_availability():
            print("Error: Cannot connect to Together.ai API")
            print("Please check your API key and internet connection")
            exit(1)

        print("Testing Together.ai client...")
        test_prompt = "Write a short paragraph about artificial intelligence."
        result = client.generate(test_prompt)

        if "error" in result:
            print(f"Error: {result['error']}")
        else:
            print(f"Response: {result['response'][:100]}...")
            print(f"Metrics: {result['metrics']}")

    except ValueError as e:
        print(f"Error: {e}")

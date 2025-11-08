"""
Langfuse Integration for Token Tracking
Tracks and logs token metrics to Langfuse for observability
"""

import os
from typing import Dict, Any, Optional
from langfuse import Langfuse
from langfuse.decorators import observe, langfuse_context


class LangfuseTracker:
    def __init__(
        self,
        public_key: Optional[str] = None,
        secret_key: Optional[str] = None,
        host: Optional[str] = None
    ):
        """
        Initialize Langfuse tracker

        Args:
            public_key: Langfuse public key (or set LANGFUSE_PUBLIC_KEY env var)
            secret_key: Langfuse secret key (or set LANGFUSE_SECRET_KEY env var)
            host: Langfuse host URL (or set LANGFUSE_HOST env var)
        """
        self.public_key = public_key or os.getenv("LANGFUSE_PUBLIC_KEY")
        self.secret_key = secret_key or os.getenv("LANGFUSE_SECRET_KEY")
        self.host = host or os.getenv("LANGFUSE_HOST", "https://cloud.langfuse.com")

        if not self.public_key or not self.secret_key:
            raise ValueError(
                "Langfuse credentials required. Set LANGFUSE_PUBLIC_KEY and "
                "LANGFUSE_SECRET_KEY environment variables"
            )

        self.client = Langfuse(
            public_key=self.public_key,
            secret_key=self.secret_key,
            host=self.host
        )

    def track_generation(
        self,
        provider: str,
        model: str,
        prompt: str,
        response: str,
        metrics: Dict[str, Any],
        timing: Optional[Dict[str, Any]] = None,
        metadata: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Track a generation to Langfuse

        Args:
            provider: Provider name (ollama, together_ai)
            model: Model name
            prompt: Input prompt
            response: Generated response
            metrics: Token metrics dictionary
            timing: Timing information
            metadata: Additional metadata

        Returns:
            Trace ID
        """
        # Create trace
        trace = self.client.trace(
            name=f"{provider}_generation",
            metadata={
                "provider": provider,
                "model": model,
                **(metadata or {})
            }
        )

        # Create generation
        generation = trace.generation(
            name=f"{provider}_llm_call",
            model=model,
            input=prompt,
            output=response,
            usage={
                "input": metrics.get("prompt_tokens", 0),
                "output": metrics.get("completion_tokens", 0),
                "total": metrics.get("total_tokens", 0),
            },
            metadata={
                "provider": provider,
                "word_count": metrics.get("word_count", 0),
                "timing": timing or {},
            }
        )

        # Flush to ensure data is sent
        self.client.flush()

        return trace.id

    def get_token_metrics(
        self,
        trace_id: Optional[str] = None,
        limit: int = 100
    ) -> list:
        """
        Retrieve token metrics from Langfuse

        Args:
            trace_id: Specific trace ID to fetch (optional)
            limit: Number of traces to fetch

        Returns:
            List of trace data with token metrics
        """
        # Note: Langfuse SDK doesn't provide direct query methods
        # You would typically use the Langfuse web UI or API
        # For programmatic access, use the REST API
        return []

    def compare_providers(self, session_name: str = None) -> Dict[str, Any]:
        """
        Compare token metrics across providers for a session

        Args:
            session_name: Name of the session to analyze

        Returns:
            Comparison data
        """
        # This would query Langfuse API for comparison
        # For now, return placeholder structure
        return {
            "session": session_name,
            "providers": [],
            "metrics": {}
        }

    def close(self):
        """Flush and close the Langfuse client"""
        self.client.flush()


class LangfuseWrapper:
    """
    Wrapper to track API calls with Langfuse decorator
    """

    def __init__(self, tracker: LangfuseTracker):
        self.tracker = tracker

    @observe()
    def tracked_generation(
        self,
        client,
        prompt: str,
        provider: str,
        **kwargs
    ) -> Dict[str, Any]:
        """
        Execute generation with automatic Langfuse tracking

        Args:
            client: API client (Ollama or Together)
            prompt: Input prompt
            provider: Provider name
            **kwargs: Additional arguments for generation

        Returns:
            Generation result with Langfuse trace ID
        """
        # Execute generation
        result = client.generate(prompt, **kwargs)

        # Track to Langfuse if successful
        if "error" not in result:
            trace_id = self.tracker.track_generation(
                provider=provider,
                model=result.get("model", ""),
                prompt=prompt,
                response=result.get("response", ""),
                metrics=result.get("metrics", {}),
                timing=result.get("timing", {}),
                metadata={"tracked": True}
            )
            result["langfuse_trace_id"] = trace_id

        return result


if __name__ == "__main__":
    # Test the tracker
    try:
        tracker = LangfuseTracker()
        print("Langfuse tracker initialized successfully")

        # Test tracking a mock generation
        test_metrics = {
            "prompt_tokens": 10,
            "completion_tokens": 50,
            "total_tokens": 60,
            "word_count": 40
        }

        trace_id = tracker.track_generation(
            provider="test",
            model="test-model",
            prompt="Test prompt",
            response="Test response",
            metrics=test_metrics
        )

        print(f"Test trace created: {trace_id}")
        tracker.close()

    except ValueError as e:
        print(f"Error: {e}")
        print("Please set LANGFUSE_PUBLIC_KEY and LANGFUSE_SECRET_KEY environment variables")

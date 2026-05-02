import time
import functools
from typing import Callable, Any


def with_retry(
    func: Callable,
    max_attempts: int = 3,
    delay_seconds: float = 2.0,
    backoff_factor: float = 2.0,
    label: str = "",
) -> Any:
    """
    Retry any function with exponential backoff.
    This is what separates production code from student code.
    """
    last_error = None
    delay = delay_seconds

    for attempt in range(1, max_attempts + 1):
        try:
            result = func()
            if attempt > 1:
                print(f"  ✅ {label} succeeded on attempt {attempt}")
            return result

        except Exception as e:
            last_error = e
            if attempt < max_attempts:
                print(f"  ⚠️  {label} attempt {attempt} failed: {e}")
                print(f"  ⏳ Retrying in {delay:.1f}s...")
                time.sleep(delay)
                delay *= backoff_factor
            else:
                print(f"  ❌ {label} failed after {max_attempts} attempts: {e}")

    raise Exception(
        f"{label} failed after {max_attempts} attempts. Last error: {last_error}"
    )


def safe_execute(func: Callable, fallback: Any = None, label: str = "") -> Any:
    """Execute a function safely, returning fallback value on failure"""
    try:
        return func()
    except Exception as e:
        print(f"  ⚠️  {label} failed safely: {e}")
        return fallback

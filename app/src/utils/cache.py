import logging
import pickle
from functools import wraps
import os


def cache_results(cache_key_prefix):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            # Create cache directory if it doesn't exist
            cache_dir = "./cache"
            os.makedirs(cache_dir, exist_ok=True)

            # Generate the cache key and file path
            cache_key = f"{cache_key_prefix}:{':'.join(map(str, args))}:{':'.join(f'{k}={v}' for k, v in kwargs.items())}"
            cache_file = os.path.join(cache_dir, cache_key)

            # Check if the cache file exists
            if os.path.exists(cache_file):
                with open(cache_file, "rb") as f:
                    return pickle.load(f)

            # Call the original function and cache the result
            result = func(self, *args, **kwargs)
            with open(cache_file, "wb") as f:
                pickle.dump(result, f)
            return result

        return wrapper

    return decorator

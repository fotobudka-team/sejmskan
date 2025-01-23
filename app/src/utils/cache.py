import json
from functools import wraps


def cache_results(cache_key_prefix):
    def decorator(func):
        @wraps(func)
        def wrapper(self, *args, **kwargs):
            cache_key = f"{cache_key_prefix}:{args[0]}"
            cached_result = self.redis_client.get(cache_key)
            if cached_result:
                return json.loads(cached_result)

            result = func(self, *args, **kwargs)
            self.redis_client.set(cache_key, json.dumps(result))
            return result

        return wrapper

    return decorator

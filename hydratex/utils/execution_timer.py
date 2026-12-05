from functools import wraps
from time import perf_counter


def measure_execution_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):

        start_time = perf_counter()

        try:
            return func(*args, **kwargs)

        finally:
            wrapper.last_execution_time = (
                                           perf_counter() - start_time
                                          ) * 1000.0

    wrapper.last_execution_time = 0.0

    return wrapper

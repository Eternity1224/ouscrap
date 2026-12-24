import time


def retry(func, attempts: int = 3, delay: float = 1.0):
    if attempts < 1:
        raise ValueError("attempts doit etre >= 1")
    last = None
    for attempt in range(attempts):
        try:
            return func()
        except Exception as e:
            last = e
            if attempt < attempts - 1:
                time.sleep(delay)
    raise last

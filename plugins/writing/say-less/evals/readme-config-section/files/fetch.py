import os, time, urllib.request

RETRIES = int(os.environ.get("FETCH_RETRIES", "3"))
BACKOFF = float(os.environ.get("FETCH_BACKOFF_SECONDS", "2"))


def fetch(url):
    for attempt in range(RETRIES + 1):
        try:
            return urllib.request.urlopen(url, timeout=30).read()
        except OSError:
            if attempt == RETRIES:
                raise
            time.sleep(BACKOFF * 2 ** attempt)

import http.client
import json
import os
import urllib.parse
import urllib.request

RANDOM_ARTICLE_URL = os.environ["RANDOM_ARTICLE_URL"]
TODO_BACKEND_URL = os.environ["TODO_BACKEND_URL"]
USER_AGENT = os.environ["USER_AGENT"]

def random_article_url():
    parsed = urllib.parse.urlsplit(RANDOM_ARTICLE_URL)
    conn = http.client.HTTPSConnection(parsed.netloc, timeout=10)
    conn.request("GET", parsed.path, headers={"User-Agent": USER_AGENT})
    response = conn.getresponse()
    location = response.getheader("Location")
    conn.close()
    if not location:
        raise RuntimeError(f"No Location header in the response (status {response.status})")
    return urllib.parse.urljoin(RANDOM_ARTICLE_URL, location)

def create_todo(text):
    request = urllib.request.Request(
        TODO_BACKEND_URL,
        data=json.dumps({"text": text}).encode(),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(request, timeout=10):
        pass

def main():
    url = random_article_url()
    print(f"Random article: {url}", flush=True)
    create_todo(f"Read {url}")
    print("Todo created", flush=True)

if __name__ == "__main__":
    main()
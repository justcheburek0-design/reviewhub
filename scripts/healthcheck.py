"""Health check script for ReviewHub."""
import sys
import urllib.request
import json


def check_health(base_url="http://localhost:8000"):
    """Check if the application is healthy."""
    try:
        req = base_url.rstrip("/") + "/health"
        request = urllib.request.Request(req)
        with urllib.request.urlopen(request, timeout=5) as res:
            data = json.loads(res.read())
            if data.get("status") == "healthy":
                print("HEALTHY")
                return 0
            print("UNHEALTHY: " + json.dumps(data))
            return 1
    except Exception as e:
        print("ERROR: " + str(e))
        return 1


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else "http://localhost:8000"
    sys.exit(check_health(url))

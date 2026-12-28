"""Check one explicitly authorized TLS endpoint using system trust."""
import argparse
import json
import socket
import ssl
from datetime import datetime, timezone

def assess(cert, now, warning_days):
    expiry = datetime.fromtimestamp(ssl.cert_time_to_seconds(cert["notAfter"]), timezone.utc)
    seconds = (expiry - now).total_seconds()
    return {"expires_utc": expiry.isoformat(), "days_remaining": seconds / 86400,
            "status": "expired" if seconds <= 0 else "warning" if seconds <= warning_days * 86400 else "ok"}

def check(host, port, warning_days):
    context = ssl.create_default_context()
    with socket.create_connection((host, port), timeout=5) as raw:
        with context.wrap_socket(raw, server_hostname=host) as conn:
            return assess(conn.getpeercert(), datetime.now(timezone.utc), warning_days)

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("host")
    p.add_argument("--port", type=int, default=443)
    p.add_argument("--warning-days", type=int, default=30)
    a = p.parse_args()
    if not 1 <= a.port <= 65535 or a.warning_days < 0:
        p.error("Invalid port or warning threshold")
    try:
        result = check(a.host, a.port, a.warning_days)
    except (OSError, ValueError) as exc:
        print(json.dumps({"host": a.host, "status": "error", "error": str(exc)}))
        return 2
    print(json.dumps({"host": a.host, **result}))
    return 0 if result["status"] == "ok" else 1

if __name__ == "__main__":
    raise SystemExit(main())

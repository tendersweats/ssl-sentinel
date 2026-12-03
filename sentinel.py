"""Inspect a server's verified TLS certificate and expiry."""
import argparse
import datetime as dt
import json
import socket
import ssl
from concurrent.futures import ThreadPoolExecutor


def days_remaining(not_after, now=None):
    expires = dt.datetime.fromtimestamp(ssl.cert_time_to_seconds(not_after), dt.timezone.utc)
    return (expires - (now or dt.datetime.now(dt.timezone.utc))).days


def inspect(host, port=443, timeout=5, warn=30):
    result = {'host': host, 'port': port}
    try:
        with socket.create_connection((host, port), timeout=timeout) as raw:
            with ssl.create_default_context().wrap_socket(raw, server_hostname=host) as conn:
                cert = conn.getpeercert()
                days = days_remaining(cert['notAfter'])
                result.update(expires=cert['notAfter'], days_remaining=days,
                              tls=conn.version(), status='warning' if days < warn else 'ok')
    except (OSError, ValueError) as exc:
        result.update(status='error', error=str(exc))
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('hosts', nargs='+', help='DNS hostnames, without URL schemes')
    parser.add_argument('--port', type=int, default=443)
    parser.add_argument('--timeout', type=float, default=5)
    parser.add_argument('--warn-days', type=int, default=30)
    args = parser.parse_args()
    if not 1 <= args.port <= 65535 or args.timeout <= 0 or args.warn_days < 0:
        parser.error('Invalid port, timeout or warning threshold')
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = list(pool.map(lambda host: inspect(host, args.port, args.timeout, args.warn_days), args.hosts))
    print(json.dumps(results, indent=2))
    return 2 if any(r['status']=='error' for r in results) else int(any(r['status']=='warning' for r in results))


if __name__ == '__main__':
    raise SystemExit(main())

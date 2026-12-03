# SSL Sentinel

A dependency-free Python CLI for checking verified HTTPS/TLS certificate expiry across multiple hostnames. Useful for hosting operators, developers and migration teams.

## Usage

Requires Python 3.9+. Run directly:

```sh
python sentinel.py example.com www.example.com --warn-days 30
```

Or install locally with `python -m pip install .` and use `ssl-sentinel`.

Output is JSON. Exit codes: 0 all healthy; 1 certificate expires within the warning threshold; 2 connection or certificate verification failure. Checks run concurrently with up to eight workers. Use `--port` and `--timeout` to customize connections.

Certificate validation uses Python's default trust store and hostname verification. Invalid or expired certificates are reported as errors, not inspected with verification disabled. This is a point-in-time check, not a comprehensive TLS audit or continuous monitoring service. A warning threshold uses whole remaining days rounded down.

## Tests

`python -m unittest discover -s tests -v`

## Contributing

Reproducible bug reports, tests and small focused pull requests are welcome. Never include credentials or private customer hostnames in reports. Potential improvements include CSV input, scheduled CI examples and structured certificate error categories.

MIT license. Early-stage project; no adoption metrics are claimed.

# Uptime Monitor

A tiny uptime monitor in pure Python — **zero external dependencies**.
Checks HTTP(S) endpoints (with expected status code) and raw TCP ports,
prints a clear status report, appends every check to a log file, and exits
non-zero when something is down, so it drops straight into cron or CI.

## Usage

```bash
python3 uptime_monitor.py                 # one round of checks
python3 uptime_monitor.py --watch 60      # check every 60 seconds
python3 uptime_monitor.py --config my-targets.json --log checks.log
```

Example output:

```
2026-12-31T03:30:00Z [UP  ] Example - HTTP 200 (412 ms)
2026-12-31T03:30:01Z [UP  ] GitHub - HTTP 200 (688 ms)
2026-12-31T03:30:01Z [UP  ] Cloudflare DNS - TCP 1.1.1.1:53 open (38 ms)
Summary: 3/3 up
```

## Configuration

Targets live in [`targets.json`](targets.json):

```json
{
  "targets": [
    { "name": "My API", "url": "https://api.example.com/health", "timeout": 5, "expect_status": 200 },
    { "name": "PostgreSQL", "host": "db.example.com", "port": 5432, "timeout": 3 }
  ]
}
```

| Field           | Applies to | Meaning                                  |
|-----------------|------------|------------------------------------------|
| `name`          | both       | Label shown in the report                |
| `url`           | HTTP       | URL to GET                               |
| `expect_status` | HTTP       | Expected status code (default `200`)     |
| `host` / `port` | TCP        | Address to open a TCP connection to      |
| `timeout`       | both       | Seconds before the check fails (default 5)|

## Run it on a schedule (cron)

```cron
*/5 * * * * cd /opt/uptime-monitor && python3 uptime_monitor.py >> cron.log 2>&1
```

## License

MIT — see [LICENSE](LICENSE).

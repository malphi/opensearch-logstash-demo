#!/usr/bin/env python3
"""Generate demo logs: nginx combined access log + JSON application log."""
import json, random, sys
from datetime import datetime, timedelta, timezone

random.seed(int(sys.argv[2]) if len(sys.argv) > 2 else 42)
n = int(sys.argv[1]) if len(sys.argv) > 1 else 300
now = datetime.now(timezone.utc)
ips = [f"10.{random.randint(0,255)}.{random.randint(0,255)}.{random.randint(1,254)}" for _ in range(40)]
paths = ["/", "/api/v1/orders", "/api/v1/orders/{id}", "/api/v1/users/{id}", "/api/v1/cart",
         "/api/v1/search?q=shoes", "/static/app.js", "/static/style.css", "/login", "/healthz"]
uas = ["Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Safari/537.36",
       "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_5) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.5 Safari/605.1.15",
       "Mozilla/5.0 (iPhone; CPU iPhone OS 17_5 like Mac OS X) AppleWebKit/605.1.15 Mobile/15E148",
       "curl/8.5.0", "ELB-HealthChecker/2.0"]
services = ["order-service", "user-service", "payment-service", "inventory-service"]
msgs = {
    "INFO": ["order created", "user login success", "payment authorized", "stock reserved", "cache refreshed"],
    "WARN": ["slow query detected", "retrying downstream call", "connection pool near capacity"],
    "ERROR": ["payment gateway timeout", "NullPointerException in OrderController", "db deadlock detected"],
}

with open("/var/log/demo/nginx-access.log", "a") as nf, open("/var/log/demo/app.log", "a") as af:
    for i in range(n):
        ts = now - timedelta(seconds=random.randint(0, 86400))
        status = random.choices([200, 201, 301, 304, 400, 401, 404, 500, 502, 503],
                                [60, 8, 3, 5, 4, 3, 8, 4, 3, 2])[0]
        method = random.choices(["GET", "POST", "PUT", "DELETE"], [70, 20, 6, 4])[0]
        path = random.choice(paths).replace("{id}", str(random.randint(1000, 9999)))
        size = random.randint(200, 50000) if status < 400 else random.randint(100, 800)
        nf.write(f'{random.choice(ips)} - - [{ts.strftime("%d/%b/%Y:%H:%M:%S +0000")}] '
                 f'"{method} {path} HTTP/1.1" {status} {size} "-" "{random.choice(uas)}"\n')
        level = random.choices(["INFO", "WARN", "ERROR"], [75, 15, 10])[0]
        af.write(json.dumps({
            "timestamp": ts.strftime("%Y-%m-%dT%H:%M:%S.") + f"{ts.microsecond // 1000:03d}Z",
            "level": level, "service": random.choice(services),
            "trace_id": "%032x" % random.getrandbits(128),
            "latency_ms": round(random.lognormvariate(4, 0.8), 1),
            "user_id": random.randint(1, 500), "message": random.choice(msgs[level]),
        }) + "\n")
print(f"wrote {n} nginx lines + {n} app lines")

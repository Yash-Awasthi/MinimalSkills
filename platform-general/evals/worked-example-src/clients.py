import json, random, time, urllib.error, urllib.request, uuid

def http(method, url, body=None, headers=None, timeout=5):
    data = json.dumps(body).encode() if body is not None else None
    req = urllib.request.Request(url, data=data, method=method, headers={"Content-Type": "application/json", **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=timeout) as r: return r.status, dict(r.headers), json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        try: return e.code, dict(e.headers), json.loads(e.read() or b"{}")
        finally: e.close()

# ---- the tempting client: retry everything, immediately, five times, no key ------------------------------------
def naive_create(base, order):
    for _ in range(5):
        try:
            status, _, body = http("POST", f"{base}/v1/orders", order)
            if status == 200: return body
        except Exception: pass
    raise RuntimeError("gave up")

# ---- the disciplined client ---------------------------------------------------------------------------------------
class BudgetExceeded(Exception): pass
class Terminal(Exception): pass

class Client:
    def __init__(self, base, max_units, deadline_s=30, sleep=time.sleep, dry_run=False, log=None, timeout=2):
        self.base, self.max_units, self.deadline_s, self.sleep, self.dry_run, self.timeout = base, max_units, deadline_s, sleep, dry_run, timeout
        self.units_spent, self.sleeps, self.log = 0, [], log if log is not None else []
    def _wait(self, attempt, retry_after):
        delay = max(retry_after or 0, random.uniform(0, min(8, 0.25 * 2 ** attempt)))            # full jitter, never below Retry-After
        self.sleeps.append(round(delay, 2)); self.sleep(delay)
    def call(self, method, path, body=None, key=None, idempotent=False):
        if self.dry_run: self.log.append(("DRY", method, path)); return {"dry_run": True, "estimated_units": 1}
        if self.units_spent + 1 > self.max_units: raise BudgetExceeded(f"ceiling {self.max_units} units reached")
        start = time.monotonic(); safe_to_retry = idempotent or key is not None
        for attempt in range(4):
            if time.monotonic() - start > self.deadline_s: raise TimeoutError("total deadline")
            try:
                status, headers, data = http(method, self.base + path, body, {"Idempotency-Key": key} if key else {}, timeout=self.timeout)
            except Exception as e:                                                                  # timeout or connection error
                if not safe_to_retry: raise
                if attempt < 3: self._wait(attempt, None)
                continue
            if status != 429: self.units_spent += 1                                                 # billing assumption: processed requests cost a unit
            if status == 200: self.log.append((method, path, status)); return data
            if status in (400, 401, 403, 404, 422): raise Terminal(f"{status} {data}")             # never retry client errors
            if status == 429 or status >= 500:
                if not safe_to_retry: raise Terminal(f"{status}: not safe to retry without an idempotency key")
                if self.units_spent + 1 > self.max_units: raise BudgetExceeded("ceiling reached while retrying")
                if attempt < 3: self._wait(attempt, float(headers.get("Retry-After", 0)) if status == 429 else None)
                continue
        raise Terminal("retries exhausted")
    def create_order(self, order):
        key = str(uuid.uuid5(uuid.NAMESPACE_URL, f"{order['customer']}|{order['item']}"))         # stable per logical order
        data = self.call("POST", "/v1/orders", order, key=key)
        if "id" not in data: raise Terminal("malformed response")                                  # parse the boundary
        return data

"""Webhook receiver: signature check (Stripe-style scheme), replay window, atomic dedupe."""
import hashlib, hmac, json, sqlite3, time


def sign(secret: str, t: int, raw: bytes) -> str:
    return hmac.new(secret.encode(), f"{t}.".encode() + raw, hashlib.sha256).hexdigest()


def parse_header(header: str):
    t, sigs = None, []
    for part in header.split(","):
        k, _, v = part.partition("=")
        if k == "t":
            try:
                t = int(v)
            except ValueError:
                return None, []
        elif k == "v1":
            sigs.append(v)
    return t, sigs


def verify(secrets, header, raw: bytes, now=None, tolerance=300) -> bool:
    """secrets: current and previous secret during rotation. raw: the exact bytes received."""
    now = int(time.time()) if now is None else now
    t, sigs = parse_header(header or "")
    if t is None or not sigs:
        return False
    if abs(now - t) > tolerance:          # stale or too far in the future
        return False
    for secret in secrets:
        expected = sign(secret, t, raw).encode()
        for s in sigs:                    # several v1= values appear during secret rotation
            if hmac.compare_digest(expected, s.encode()):   # unequal lengths return False, no exception
                return True
    return False


def connect(path):
    conn = sqlite3.connect(path, timeout=30)
    conn.execute("CREATE TABLE IF NOT EXISTS processed (event_id TEXT PRIMARY KEY)")
    conn.execute("CREATE TABLE IF NOT EXISTS processed_naive (event_id TEXT)")      # no unique constraint
    conn.execute("CREATE TABLE IF NOT EXISTS accounts (id TEXT PRIMARY KEY, balance INTEGER NOT NULL)")
    return conn


def apply_event(conn, raw: bytes) -> str:
    """Dedupe and effect in ONE transaction; the unique key decides who wins a race."""
    ev = json.loads(raw)
    with conn:
        cur = conn.execute("INSERT OR IGNORE INTO processed(event_id) VALUES (?)", (ev["id"],))
        if cur.rowcount == 0:
            return "duplicate"
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (ev["amount_cents"], ev["account"]))
    return "applied"


def apply_event_naive(conn, raw: bytes) -> str:
    """The tempting version: check, then act. Correct sequentially, wrong under concurrency."""
    ev = json.loads(raw)
    if conn.execute("SELECT 1 FROM processed_naive WHERE event_id = ?", (ev["id"],)).fetchone():
        return "duplicate"
    time.sleep(0.01)                      # widen the window between the check and the write
    with conn:
        conn.execute("INSERT INTO processed_naive(event_id) VALUES (?)", (ev["id"],))
        conn.execute("UPDATE accounts SET balance = balance + ? WHERE id = ?", (ev["amount_cents"], ev["account"]))
    return "applied"

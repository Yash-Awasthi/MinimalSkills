The webhook receiver now handles each event once, even when the provider delivers it twelve times at the same moment. In a test with 12 simultaneous deliveries, the old check-then-act handler credited 60,000 cents instead of 5,000. The new handler inserts the event id under a unique key in the same transaction as the credit, so one delivery wins and the other eleven are ignored.

It also rejects a request when the signature does not match the raw body, when the timestamp is more than 300 seconds off, or when the header is malformed. During a secret rotation it accepts either secret.

What it does not cover: a handler that takes longer than the provider's timeout will still see retries, so slow work belongs on a queue. The tests run against SQLite; run the concurrency test against your own database before relying on it.

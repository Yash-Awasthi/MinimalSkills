def dedupe_emails(emails):
    seen = {}
    for e in emails:
        e = e.strip()
        if e:
            seen.setdefault(e.lower(), e)
    return list(seen.values())

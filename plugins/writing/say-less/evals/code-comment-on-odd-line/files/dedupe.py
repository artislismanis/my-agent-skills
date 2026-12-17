def dedupe(rows):
    rows = sorted(rows, key=lambda r: r['updated_at'], reverse=True)
    seen = set()
    out = []
    for r in rows:
        if r['id'] in seen:
            continue
        seen.add(r['id'])
        out.append(r)
    return out

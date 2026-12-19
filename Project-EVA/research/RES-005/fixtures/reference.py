"""EVA-owned synthetic reference; not DEVONthink behavior."""
def rank(query, records):
    words=set(query.casefold().split())
    return sorted(((r["id"],len(words & set(r["text"].casefold().split()))) for r in records),key=lambda x:(-x[1],x[0]))

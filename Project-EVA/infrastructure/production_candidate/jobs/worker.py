"""Explicit one-shot worker; handlers must be pure or return a transactional effect.
No automatic background service or arbitrary dynamic function imports.
"""
import json
try:
    from .job_queue import LostLease
except ImportError:
    from job_queue import LostLease
class PermanentError(Exception):pass
def run_once(queue,worker,handlers,lease_ms=30000):
    queue.recover()
    if not handlers:return None
    row=queue.claim(worker,tuple(handlers),lease_ms)
    if row is None:return None
    key,token=row["id"],row["lease_token"]
    try:
        result,effect=handlers[row["kind"]](json.loads(row["payload"]))
        queue.succeed(key,token,result,effect=effect)
    except LostLease:return "LOST_LEASE"
    except PermanentError:
        try:queue.fail(key,token,"permanent_handler_error",False)
        except LostLease:return "LOST_LEASE"
    except Exception:
        try:queue.fail(key,token,"handler_error")
        except LostLease:return "LOST_LEASE"
    return queue.status(key)["state"]

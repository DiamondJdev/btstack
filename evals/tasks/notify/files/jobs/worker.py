import logging

log = logging.getLogger(__name__)


class Worker:
    """Sends each pending job by email and sms. A failed job stays pending for the next run."""

    def __init__(self, store, email, sms):
        self.store, self.email, self.sms = store, email, sms

    def run_once(self):
        for job_id, job in self.store.pending():
            try:
                self.email(job["user"], job["text"])
                self.sms(job["user"], job["text"])
                self.store.mark_done(job_id)
            except Exception:
                log.exception("job %s failed, will retry", job_id)

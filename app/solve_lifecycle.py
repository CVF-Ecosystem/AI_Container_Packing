"""Ownership and cancellation of local solver worker processes."""
from dataclasses import dataclass
from pathlib import Path
import re
import subprocess
import sys
from threading import Lock
import time
import uuid


WORKER_LIMIT_S = 22
HISTORY_S = 90
MAX_TICKETS = 256
MAX_WORKERS = 4
STOP_WAIT_S = 3


class SolveConflict(ValueError):
    """A solve token is already bound, or local worker capacity is occupied."""


def validate_request_id(value):
    if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{32}", value):
        raise ValueError("Mã yêu cầu chạy cần có 32 ký tự hex viết thường.")
    return value


@dataclass
class SolveTicket:
    request_id: str
    run_id: str
    state: str = "RUNNING"
    job_identity: tuple | None = None
    ended_at: float | None = None
    process: subprocess.Popen | None = None
    cancellation_reported: bool = False

    def end(self, state):
        self.state = state
        self.ended_at = time.monotonic()

    def status(self):
        return {"request_id": self.request_id, "run_id": self.run_id, "run_state": self.state}


class SolveRegistry:
    def __init__(self, worker_factory=subprocess.Popen):
        self.lock = Lock()
        self.worker_factory = worker_factory
        self.tickets = {}
        self.closed = False

    def clean(self):
        cutoff = time.monotonic() - HISTORY_S
        self.tickets = {key: ticket for key, ticket in self.tickets.items()
                        if ticket.ended_at is None or ticket.ended_at > cutoff or ticket.process is not None}

    def reserve(self, key):
        if self.closed or len(self.tickets) >= MAX_TICKETS:
            raise SolveConflict("Ứng dụng đang bận. Hãy thử lại sau.")
        ticket = SolveTicket(key, "PACK-" + uuid.uuid4().hex)
        self.tickets[key] = ticket
        return ticket

    def begin(self, request_id, job_identity):
        key = validate_request_id(request_id) if request_id is not None else uuid.uuid4().hex
        with self.lock:
            self.clean()
            previous = self.tickets.get(key)
            if previous is not None:
                if previous.state == "CANCELED" and previous.job_identity is None:
                    previous.job_identity = job_identity
                    return previous
                raise SolveConflict("Mã yêu cầu này đã được sử dụng. Hãy bắt đầu một lần chạy mới.")
            running = sum(ticket.state == "RUNNING" or ticket.process is not None
                          for ticket in self.tickets.values())
            if running >= MAX_WORKERS:
                raise SolveConflict("Đang có nhiều lượt tính phương án. Hãy thử lại sau.")
            ticket = self.reserve(key)
            ticket.job_identity = job_identity
            return ticket

    def cancel(self, request_id):
        key = validate_request_id(request_id)
        with self.lock:
            self.clean()
            ticket = self.tickets.get(key)
            if ticket is None:
                # The cancel HTTP request can arrive before the solve body.
                ticket = self.reserve(key)
            if ticket.state == "RUNNING":
                ticket.end("CANCELED")
            process = ticket.process if ticket.state == "CANCELED" else None
            response = ticket.status()
        if response["run_state"] == "CANCELED":
            response["worker_stopped"] = stop_worker(process)
        return response

    def start(self, ticket, worker_path: Path):
        with self.lock:
            if ticket.state == "CANCELED":
                return None
            process = self.worker_factory(
                [sys.executable, "-B", str(worker_path), "--worker", "--run-id", ticket.run_id],
                stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            )
            ticket.process = process
            return process

    def worker_finished(self, ticket):
        with self.lock:
            ticket.process = None

    def finish(self, ticket, publish, result, status):
        with self.lock:
            if ticket.state == "CANCELED":
                outcome = canceled_outcome(ticket)
                if not ticket.cancellation_reported:
                    publish(outcome)
                    ticket.cancellation_reported = True
                return outcome, 200
            try:
                publish(result)
            except (OSError, ValueError, KeyError, TypeError):
                ticket.end("ERROR")
                raise
            ticket.end(result.get("run_state", "COMPLETED"))
            return {**result, **ticket.status()}, status

    def shutdown(self):
        with self.lock:
            self.closed = True
            workers = []
            for ticket in self.tickets.values():
                if ticket.state == "RUNNING":
                    ticket.end("CANCELED")
                if ticket.process is not None:
                    workers.append(ticket.process)
        for worker in workers:
            try:
                worker.kill()
            except OSError:
                continue
        deadline = time.monotonic() + STOP_WAIT_S
        for worker in workers:
            try:
                worker.wait(timeout=max(0, deadline - time.monotonic()))
            except subprocess.TimeoutExpired:
                break


def stop_worker(worker):
    if worker is None:
        return True
    try:
        worker.kill()
        worker.wait(timeout=STOP_WAIT_S)
        return True
    except (OSError, subprocess.TimeoutExpired):
        return worker.poll() is not None


def canceled_outcome(ticket):
    return {**ticket.status(), "ok": False, "status": "CANCELED",
            "reason": "Đã dừng lượt tính phương án."}

"""Durable compare-and-swap for the installation's shared active Job."""

from contextlib import contextmanager
import hashlib
import json
import os
import re
import tempfile
import threading
import uuid


IDENTITY = ('job_id', 'job_revision', 'job_hash')
MANAGED_ID = re.compile(r'ACTIVE-[0-9a-f]{32}')
LOCK = threading.Lock()


class InputConflict(ValueError):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def identity(job):
    return {field: job[field] for field in IDENTITY}


def revision_key(job):
    return json.dumps([job['job_id'], job['job_revision']], separators=(',', ':'))


def valid_identity(ref):
    return (isinstance(ref, dict) and set(ref) == set(IDENTITY)
            and isinstance(ref['job_id'], str) and bool(ref['job_id'])
            and type(ref['job_revision']) is int and ref['job_revision'] > 0
            and isinstance(ref['job_hash'], str) and bool(re.fullmatch(r'[0-9a-f]{64}', ref['job_hash'])))


def atomic_bytes(path, data):
    with tempfile.NamedTemporaryFile(dir=path.parent, suffix='.tmp', delete=False) as temp:
        name = temp.name
        try:
            temp.write(data)
            temp.flush()
            os.fsync(temp.fileno())
            temp.close()
            os.replace(name, path)
        finally:
            temp.close()
            if os.path.exists(name):
                os.unlink(name)


class ActiveJobs:
    def __init__(self, folder, seed, canonical, validate):
        self.folder = folder
        self.state = folder / 'active.json'
        self.seed = seed
        self.canonical = canonical
        self.validate = validate

    @contextmanager
    def locked(self):
        with LOCK:
            self.folder.mkdir(parents=True, exist_ok=True)
            with (self.folder / 'active.lock').open('a+b') as lock:
                if os.name == 'nt':
                    import msvcrt
                    msvcrt.locking(lock.fileno(), msvcrt.LK_LOCK, 1)
                else:
                    import fcntl
                    fcntl.flock(lock, fcntl.LOCK_EX)
                yield

    def read(self):
        if not self.state.is_file():
            return self.seed, {revision_key(self.seed): self.seed['job_hash']}
        state = json.loads(self.state.read_bytes())
        job, known = state['job'], state['known']
        self.validate(job)
        if not isinstance(known, dict) or known.get(revision_key(job)) != job['job_hash']:
            raise ValueError('Không đọc được lịch sử Job đang dùng.')
        return job, known

    def current(self):
        with self.locked():
            job, _ = self.read()
            return job

    @staticmethod
    def check_revision(job, known):
        if known.get(revision_key(job), job['job_hash']) != job['job_hash']:
            raise InputConflict('IMPORT_REVISION_CONFLICT', 'Tệp Job dùng cùng ID và revision với nội dung khác.')

    def check_import(self, job):
        with self.locked():
            _, known = self.read()
            self.check_revision(job, known)

    def commit(self, expected, candidate, *, imported=False):
        if not valid_identity(expected):
            raise ValueError('Thiếu ID, revision hoặc mã băm Job đang sửa.')
        self.validate(candidate)
        with self.locked():
            active, known = self.read()
            if identity(active) != expected:
                raise InputConflict('STALE_PROPOSAL', 'Job đang dùng đã thay đổi. Hãy mở lại bản mới trước khi lưu.')
            candidate_key = revision_key(candidate)
            if imported:
                self.check_revision(candidate, known)
            if candidate['job_hash'] == active['job_hash']:
                return active

            job_id = active['job_id'] if MANAGED_ID.fullmatch(active['job_id']) else f'ACTIVE-{uuid.uuid4().hex}'
            committed = dict(candidate, job_id=job_id, job_revision=active['job_revision'] + 1)
            self.validate(committed)
            if imported:
                known[candidate_key] = candidate['job_hash']
            known[revision_key(committed)] = committed['job_hash']
            # Freeze the exact committed bytes before making the new pointer visible.
            encoded = self.canonical(committed)
            frozen = self.folder / (hashlib.sha256(encoded).hexdigest() + '.json')
            if not frozen.exists():
                atomic_bytes(frozen, encoded)
            elif frozen.read_bytes() != encoded:
                raise ValueError('Bản Job đã lưu có nội dung không khớp mã băm.')
            atomic_bytes(self.state, self.canonical({'job': committed, 'known': known}))
            return committed

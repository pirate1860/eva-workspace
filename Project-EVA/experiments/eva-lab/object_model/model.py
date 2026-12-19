"""Independent in-memory domain experiment; not production storage."""
from dataclasses import dataclass, field
from uuid import uuid4
from hashlib import sha256

@dataclass
class Document:
    library: str
    name: str
    versions: list[str]
    revision: int = 0
    placements: set[str] = field(default_factory=set)
    trashed: bool = False

class Model:
    def __init__(self):
        self.groups = {}
        self.docs = {}
        self.blobs = {}
    def group(self, library, name):
        key = str(uuid4())
        self.groups[key] = (library, name)
        return key
    def _group(self, library, group):
        if self.groups[group][0] != library:
            raise ValueError("cross-library placement")
    def _blob(self, data):
        key = sha256(data).hexdigest()
        self.blobs.setdefault(key, bytes(data))
        return key
    def _active(self, key):
        d = self.docs[key]
        if d.trashed:
            raise ValueError("trashed document")
        return d
    def create(self, library, group, name, data):
        self._group(library, group)
        key = str(uuid4())
        self.docs[key] = Document(library, name, [self._blob(data)], placements={group})
        return key
    def replicate(self, key, group):
        d = self._active(key)
        self._group(d.library, group)
        d.placements.add(group)
    def duplicate(self, key, group):
        d = self._active(key)
        return self.create(self.groups[group][0], group, d.name, self.blobs[d.versions[-1]])
    def edit(self, key, data, expected_revision):
        d = self._active(key)
        if expected_revision != d.revision:
            raise ValueError("revision conflict")
        new = self._blob(data)
        if new != d.versions[-1]:
            d.versions.append(new)
            d.revision += 1
    def rename(self, key, name):
        self._active(key).name = name
    def remove(self, key, group):
        d = self._active(key)
        d.placements.remove(group)
        if not d.placements:
            d.trashed = True
    def restore(self, key, group):
        d = self.docs[key]
        if not d.trashed:
            raise ValueError("not trashed")
        self._group(d.library, group)
        d.placements.add(group)
        d.trashed = False
    def read(self, key):
        d = self._active(key)
        return self.blobs[d.versions[-1]]
    def list_group(self, group):
        return {k for k,d in self.docs.items() if not d.trashed and group in d.placements}

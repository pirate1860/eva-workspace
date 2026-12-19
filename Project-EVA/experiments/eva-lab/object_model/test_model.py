import unittest
from model import Model
class TestModel(unittest.TestCase):
    def setUp(self):
        self.m=Model()
        self.a=self.m.group("L1","A")
        self.b=self.m.group("L1","B")
        self.c=self.m.group("L2","C")
        self.d=self.m.create("L1",self.a,"Example",b"alpha")
    def test_identity(self):
        self.m.replicate(self.d,self.b)
        self.assertEqual(self.m.list_group(self.a),self.m.list_group(self.b))
    def test_replicate_idempotent(self):
        self.m.replicate(self.d,self.a)
        self.assertEqual(len(self.m.docs[self.d].placements),1)
    def test_shared_rename(self):
        self.m.replicate(self.d,self.b)
        self.m.rename(self.d,"Changed")
        self.assertEqual(self.m.docs[next(iter(self.m.list_group(self.b)))].name,"Changed")
    def test_shared_edit(self):
        self.m.replicate(self.d,self.b)
        self.m.edit(self.d,b"beta",0)
        self.assertEqual(self.m.read(next(iter(self.m.list_group(self.b)))),b"beta")
    def test_duplicate_identity_and_content(self):
        other=self.m.duplicate(self.d,self.b)
        self.assertNotEqual(other,self.d)
        self.assertEqual(len(self.m.blobs),1)
        self.m.edit(other,b"beta",0)
        self.assertEqual(self.m.read(self.d),b"alpha")
    def test_cross_library_replicate(self):
        with self.assertRaises(ValueError): self.m.replicate(self.d,self.c)
        self.assertEqual(self.m.docs[self.d].placements,{self.a})
    def test_cross_library_duplicate(self):
        other=self.m.duplicate(self.d,self.c)
        self.assertEqual(self.m.docs[other].library,"L2")
    def test_remove_single(self):
        self.m.replicate(self.d,self.b)
        self.m.remove(self.d,self.a)
        self.assertEqual(self.m.read(self.d),b"alpha")
    def test_trash_last(self):
        self.m.remove(self.d,self.a)
        self.assertTrue(self.m.docs[self.d].trashed)
        with self.assertRaises(ValueError): self.m.read(self.d)
    def test_restore(self):
        self.m.remove(self.d,self.a)
        self.m.restore(self.d,self.b)
        self.assertEqual(self.m.list_group(self.b),{self.d})
    def test_revision_conflict(self):
        self.m.edit(self.d,b"beta",0)
        with self.assertRaises(ValueError): self.m.edit(self.d,b"gamma",0)
        self.assertEqual(self.m.read(self.d),b"beta")
    def test_immutable_history(self):
        old=self.m.docs[self.d].versions[0]
        self.m.edit(self.d,b"beta",0)
        self.assertEqual(self.m.blobs[old],b"alpha")
        self.assertEqual(len(self.m.docs[self.d].versions),2)
    def test_noop_edit(self):
        self.m.edit(self.d,b"alpha",0)
        self.assertEqual(self.m.docs[self.d].revision,0)
    def test_restore_cross_library_rejected(self):
        self.m.remove(self.d,self.a)
        with self.assertRaises(ValueError): self.m.restore(self.d,self.c)
        self.assertTrue(self.m.docs[self.d].trashed)
if __name__=="__main__": unittest.main()

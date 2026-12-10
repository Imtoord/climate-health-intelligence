import hashlib
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from research.model_snapshot import fingerprint,FILES,MODULES

class SnapshotTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path=Path(self.tmp.name)
        for name in FILES:
            p=self.path/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(b"fixture")
        (self.path/"modules.json").write_text(json.dumps(MODULES),encoding="utf-8")
        self.digest=hashlib.sha256(b"fixture").hexdigest()
    def test_checked_fingerprint(self):
        with patch("research.model_snapshot.WEIGHT_SHA256",self.digest):
            a=fingerprint(self.path)
            self.assertTrue(a["weight_digest_verified"])
            self.assertEqual(set(a["files"]),FILES)
            (self.path/"tokenizer.json").write_bytes(b"changed fixture")
            self.assertNotEqual(a["snapshot_sha256"],fingerprint(self.path)["snapshot_sha256"])
    def test_reject_mismatch(self):
        with self.assertRaisesRegex(ValueError,"digest mismatch"):fingerprint(self.path)
    def test_reject_extra_and_unexpected_module(self):
        with patch("research.model_snapshot.WEIGHT_SHA256",self.digest):
            extra=self.path/"pytorch_model.bin";extra.write_bytes(b"fixture")
            with self.assertRaises(ValueError):fingerprint(self.path)
            extra.unlink();(self.path/"modules.json").write_text("[]",encoding="utf-8")
            with self.assertRaisesRegex(ValueError,"module configuration"):fingerprint(self.path)
    def test_missing(self):
        (self.path/"tokenizer.json").unlink()
        with self.assertRaisesRegex(ValueError,"files missing"):fingerprint(self.path)
if __name__=="__main__":unittest.main()

"""Synthetic archives only, not real checkpoints."""
import hashlib
import io
from pathlib import Path
import tarfile
import tempfile
import unittest
from types import SimpleNamespace
from unittest.mock import Mock, patch
import download
from checkpoint_archive import inspect_archive

class ArchiveChecks(unittest.TestCase):
    def test_existing_download_is_preserved_without_contacting_service(self):
        with tempfile.TemporaryDirectory() as tmp:
            output=Path(tmp)/'checkpoint.tgz'
            output.write_bytes(b'existing checkpoint')
            client=Mock()
            with patch.dict('sys.modules', {'adaption':SimpleNamespace(Adaption=client)}), patch('sys.argv',['download.py','fixture-run','--output',str(output)]):
                with self.assertRaises(FileExistsError):
                    download.main()
            client.assert_not_called()
            self.assertEqual(output.read_bytes(),b'existing checkpoint')

    def archive(self,root,entries):
        path=Path(root)/"checkpoint.tar"
        with tarfile.open(path,"w") as archive:
            for name,data,kind in entries:
                item=tarfile.TarInfo(name)
                if kind=="link":
                    item.type=tarfile.SYMTYPE
                    item.linkname="weights.bin"
                    archive.addfile(item)
                else:
                    item.size=len(data)
                    archive.addfile(item,io.BytesIO(data))
        return path

    def test_full_hashes_and_unverified_model_status(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=self.archive(tmp,[("weights.bin",b"fixture","file"),("LICENSE",b"fixture notice","file")])
            report=inspect_archive(path)
            self.assertEqual(report["files"][0]["sha256"],hashlib.sha256(b"fixture").hexdigest())
            self.assertEqual(report["archive_sha256"],hashlib.sha256(path.read_bytes()).hexdigest())
            self.assertFalse(report["model_load_verified"])
            self.assertFalse(report["license_compatibility_verified"])

    def test_empty_weight_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaises(ValueError):
                inspect_archive(self.archive(tmp,[("weights.bin",b"","file")]))

    def test_standard_root_directory_is_allowed(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'checkpoint.tar'
            with tarfile.open(path,'w') as archive:
                root=tarfile.TarInfo('./')
                root.type=tarfile.DIRTYPE
                archive.addfile(root)
                item=tarfile.TarInfo('./weights.bin')
                item.size=1
                archive.addfile(item,io.BytesIO(b'x'))
            self.assertEqual(inspect_archive(path)['weight_candidates'],['weights.bin'])

    def test_unsafe_duplicate_and_link_rejected(self):
        cases=[[("../weights.bin",b"x","file")],
               [("/weights.bin",b"x","file")],
               [("weights.bin",b"x","file"),("./weights.bin",b"x","file")],
               [("weights.bin",b"x","file"),("alias",b"","link")]]
        for entries in cases:
            with self.subTest(entries=entries), tempfile.TemporaryDirectory() as tmp:
                with self.assertRaises(ValueError):
                    inspect_archive(self.archive(tmp,entries))

    def test_truncated_payload_rejected(self):
        with tempfile.TemporaryDirectory() as tmp:
            path=self.archive(tmp,[("weights.bin",b"x"*2048,"file")])
            path.write_bytes(path.read_bytes()[:1024])
            with self.assertRaises((ValueError,tarfile.ReadError)):
                inspect_archive(path)

if __name__=="__main__":
    unittest.main()

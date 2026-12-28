import io
import sys
import tempfile
import unittest
from unittest.mock import patch
import zipfile
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from taro.migration_contract import encode, decode, import_isolated

class Migration(unittest.TestCase):
    def test_roundtrip_isolated_idempotence_conflict(self):
        files={"DADOS/fixture.json":b'{"fixture":true}',"DADOS/synthetic/example.bin":b"\x00\xff","SAIDA/fixture.txt":b"only synthetic"}
        original=files.copy()
        blob=encode(files)
        self.assertEqual(blob,encode(files))
        self.assertEqual(decode(blob),files)
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); native=root/"DADOS"; native.mkdir(); (native/"fixture.json").write_bytes(b"untouched")
            dest,status=import_isolated(blob,root)
            self.assertEqual(status,"imported")
            self.assertEqual(import_isolated(blob,root),(dest,"already-imported"))
            self.assertEqual((native/"fixture.json").read_bytes(),b"untouched")
            self.assertEqual(files,original)
            (dest/"DADOS/fixture.json").write_bytes(b"changed")
            with self.assertRaisesRegex(ValueError,"conflict"): import_isolated(blob,root)
            self.assertEqual((dest/"DADOS/fixture.json").read_bytes(),b"changed")
    def test_failed_rename_rolls_back(self):
        blob=encode({"DADOS/fixture.txt":b"synthetic"})
        with tempfile.TemporaryDirectory() as tmp:
            root=Path(tmp); (root/"native.txt").write_bytes(b"untouched")
            with patch("pathlib.Path.rename",side_effect=OSError("simulated failure")):
                with self.assertRaises(OSError): import_isolated(blob,root)
            self.assertEqual([p.name for p in root.iterdir()],["native.txt"])
            self.assertEqual((root/"native.txt").read_bytes(),b"untouched")
            self.assertEqual(import_isolated(blob,root)[1],"imported")
    def test_adversarial(self):
        for name in ("DADOS/../escape","DADOS/CON.txt","DADOS/x:stream","../DADOS/x","DADOS/cain-r24/a","DADOS//a","DADOS/foo."):
            with self.subTest(name=name),self.assertRaises(ValueError): encode({name:b"x"})
        with self.assertRaises(ValueError): encode({"DADOS/a":b"x","DADOS/A":b"y"})
        blob=encode({"DADOS/x":b"original"})
        out=io.BytesIO()
        with zipfile.ZipFile(io.BytesIO(blob)) as old,zipfile.ZipFile(out,"w") as new:
            new.writestr("manifest.json",old.read("manifest.json"));new.writestr("DADOS/x",b"tampered")
        with self.assertRaises(ValueError): decode(out.getvalue())

if __name__=="__main__":unittest.main()

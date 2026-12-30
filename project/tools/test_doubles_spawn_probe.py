import json
from pathlib import Path
import tempfile
import unittest
import doubles_spawn_probe as probe

def body(name, children=(), comment=""):
    return f"DEFINE_REX_FUNC({name}) {{\n\tPPC_FUNC_PROLOGUE();\n\t// {comment}\n" + "".join(
        f"\t{child}(ctx, base);\n" for child in children) + "}\n"

class ProbeTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.source = self.root / "game_recomp.0.cpp"
        self.source.write_text('#include "game.h"\n' + body("sub_82160698", ["sub_82100001"]) +
                               body("sub_822FBD50") +
                               body("sub_82100001") +
                               body("sub_82100002", ["sub_82160698", "sub_82100003"]) +
                               body("sub_82100003", comment="plrPlayerMgr") +
                               body("sub_82100004"), encoding="utf-8")
    def tearDown(self):
        self.tmp.cleanup()
    def test_scan_rank(self):
        r = probe.make_report(self.root)
        self.assertEqual(r["generated_function_count"], 6)
        self.assertEqual(r["direct_edges"], 3)
        self.assertEqual({x["function"] for x in r["selected"]}, {"sub_82160698","sub_822FBD50","sub_82100001","sub_82100002","sub_82100003"})
        self.assertTrue(any("local text match" in s for x in r["selected"] if x["function"] == "sub_82100003" for s in x["reasons"]))
    def test_install(self):
        r = probe.make_report(self.root, 4)
        probe.install(self.root, r)
        source = self.source.read_text()
        self.assertEqual(source.count(probe.TRACE_MARK), 4)
        self.assertIn('record<0x82160698u>', source)
        self.assertTrue((self.root / probe.HEADER).exists())
        with self.assertRaises(ValueError):
            probe.install(self.root, r)
    def test_hash_gate(self):
        r = probe.make_report(self.root)
        self.source.write_text(self.source.read_text().replace("plrPlayerMgr", "Changed"))
        before = self.source.read_text()
        with self.assertRaises(ValueError):
            probe.install(self.root, r)
        self.assertEqual(self.source.read_text(), before)
        self.assertFalse((self.root / probe.HEADER).exists())
    def test_explicit(self):
        r = probe.make_report(self.root, 4, ("sub_82100004",))
        self.assertIn("sub_82100004", {x["function"] for x in r["selected"]})
    def test_missing_anchor(self):
        self.source.write_text(body("sub_82100000"))
        with self.assertRaises(ValueError): probe.make_report(self.root)

if __name__ == "__main__":
    unittest.main()

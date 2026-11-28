import contextlib, io, os, tempfile, unittest
import jsonq


def run(text, *args):
    f = tempfile.NamedTemporaryFile("w", delete=False, suffix=".json", encoding="utf-8")
    f.write(text); f.close()
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        rc = jsonq.main([f.name, *args])
    os.unlink(f.name)
    return rc, out.getvalue(), err.getvalue()


class T(unittest.TestCase):
    def test_parse_path(self):
        self.assertEqual(jsonq.parse_path("a.b[2].c"), ["a", "b", 2, "c"])
        self.assertEqual(jsonq.parse_path("."), [])
        self.assertEqual(jsonq.parse_path("a[0][1]"), ["a", 0, 1])

    def test_bad_path(self):
        with self.assertRaises(ValueError):
            jsonq.parse_path("a[x]")

    def test_query(self):
        d = {"a": {"b": [10, 20, 30]}}
        self.assertEqual(jsonq.query(d, "a.b[1]"), 20)
        self.assertEqual(jsonq.query(d, "a.b[-1]"), 30)

    def test_missing(self):
        with self.assertRaises(KeyError):
            jsonq.query({"a": 1}, "b")
        with self.assertRaises(KeyError):
            jsonq.query({"a": [1]}, "a[5]")

    def test_cli_query_string_raw(self):
        self.assertEqual(run('{"n": "hi"}', "-q", "n"), (0, "hi\n", ""))

    def test_cli_compact(self):
        self.assertEqual(run('{"b": 1, "a": [1, 2]}', "--compact")[1], '{"b":1,"a":[1,2]}\n')

    def test_cli_pretty_sorted(self):
        out = run('{"b": 1, "a": 2}')[1]
        self.assertTrue(out.index('"a"') < out.index('"b"'))

    def test_invalid(self):
        rc, _, err = run('{"a": }')
        self.assertEqual(rc, 1)
        self.assertIn("line 1", err)

    def test_check(self):
        self.assertEqual(run("[1]", "--check")[:2], (0, "valid\n"))

    def test_not_found_exit(self):
        self.assertEqual(run("{}", "-q", "x")[0], 2)

    def test_unicode_kept(self):
        self.assertIn("عمار", run('{"n": "عمار"}', "--compact")[1])


if __name__ == "__main__":
    unittest.main()

import unittest

from bcgov import frontmatter as fm


def parse(lines: str):
    return fm.parse("---\n" + lines + "---\nbody\n")


class FrontMatterTests(unittest.TestCase):
    def test_subset_is_parsed(self):
        meta, body = parse('a: plain\nb: "x: y"\nc: [A, B]\nd:\n  - one\n  - two\n# comment\ne: []\n')
        self.assertEqual(meta, {"a": "plain", "b": "x: y", "c": ["A", "B"], "d": ["one", "two"], "e": []})
        self.assertEqual(body, "body\n")

    def test_crlf_is_accepted(self):
        meta, _ = fm.parse("---\r\nid: X\r\n---\r\nbody\r\n")
        self.assertEqual(meta, {"id": "X"})

    def test_rejections(self):
        cases = {
            "unquoted colon": "a: x: y\n",
            "duplicate key": "a: 1\na: 2\n",
            "nested mapping": "a:\n  b: c\n",
            "alias-like value": "a: *.cs\n",
            "flow mapping": "a: {b: c}\n",
            "unclosed list": "a: [x, y\n",
            "nested list": "a: [[x]]\n",
            "unclosed quote": 'a: "x\n',
            "escape in quotes": 'a: "x\\\\y"\n',
            "trailing comment": "a: x # note\n",
            "item outside key": "  - x\n",
        }
        for label, text in cases.items():
            with self.subTest(label):
                with self.assertRaises(fm.FrontMatterError):
                    parse(text)

    def test_missing_or_unterminated_block(self):
        with self.assertRaises(fm.FrontMatterError):
            fm.parse("id: X\n")
        with self.assertRaises(fm.FrontMatterError):
            fm.parse("---\nid: X\nbody\n")


if __name__ == "__main__":
    unittest.main()

import unittest
from pyassist.knowledge import KnowledgeBase
from pyassist.code_tools import explain_code, debug_code


class KnowledgeTests(unittest.TestCase):
    def setUp(self):
        self.kb = KnowledgeBase()

    def test_topics(self):
        for question, expected in [
            ("What is a dictionary?", "dicts"),
            ("Explain list comprehensions", "comprehensions"),
            ("What is a NameError?", "nameerror"),
            ("How do generators work?", "generators"),
        ]:
            with self.subTest(question=question):
                self.assertEqual(self.kb.answer(question)[0]["id"], expected)

    def test_context(self):
        lesson, mode = self.kb.answer("Give me another example", "loops")
        self.assertEqual((lesson["id"], mode), ("loops", "context"))
        self.assertEqual(self.kb.answer("List example", "loops")[0]["id"], "lists")

    def test_unmatched(self):
        self.assertIsNone(self.kb.answer("How tall is Mount Everest?")[0])


class CodeTests(unittest.TestCase):
    def test_explain(self):
        result = explain_code("x = 2\nif x > 1:\n    print(x)")
        self.assertIsNone(result["error"])
        self.assertEqual(len(result["steps"]), 2)

    def test_syntax(self):
        self.assertIn("Syntax error", explain_code("if True\n    pass")["error"])
        self.assertEqual(debug_code("if True\n    pass")[0]["kind"], "Syntax error")

    def test_common_issues(self):
        kinds = {f["kind"] for f in debug_code("def f(items=[]):\n    return [1][4] / 0")}
        self.assertEqual(kinds, {"Mutable default", "Index error", "Division by zero"})

    def test_clean(self):
        self.assertEqual(debug_code("def add(a, b):\n    return a + b"), [])


if __name__ == "__main__":
    unittest.main()

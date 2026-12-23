import unittest
from unittest.mock import patch
from pyassist.ai import chat, BackendError
from pyassist.knowledge import KnowledgeBase


class ProviderTests(unittest.TestCase):
    def test_ollama_context(self):
        turns = [{"role": "user", "text": "What is a list?"},
                 {"role": "assistant", "text": "A sequence."},
                 {"role": "user", "text": "Give an example"}]
        with patch("pyassist.ai._post", return_value={"message": {"content": "Example"}}) as post:
            self.assertEqual(chat("Ollama", turns, "qwen2.5:3b"), "Example")
        payload = post.call_args.args[1]
        self.assertEqual(payload["messages"][-1]["content"], "Give an example")
        self.assertFalse(payload["stream"])

    def test_openai_response(self):
        response = {"output": [{"type": "message", "content": [{"type": "output_text", "text": "Guido van Rossum."}]}]}
        with patch("pyassist.ai._post", return_value=response) as post:
            answer = chat("OpenAI", [{"role": "user", "text": "Who created Python?"}], "test-model", "test-key")
        self.assertEqual(answer, "Guido van Rossum.")
        self.assertFalse(post.call_args.args[1]["store"])

    @patch.dict("os.environ", {}, clear=True)
    def test_key_required(self):
        with self.assertRaisesRegex(BackendError, "API key"):
            chat("OpenAI", [], "test-model")

    def test_python_history_offline(self):
        kb = KnowledgeBase()
        self.assertEqual(kb.answer("who introduced python")[0]["id"], "history")
        self.assertEqual(kb.answer("what is python")[0]["id"], "basics")


if __name__ == "__main__":
    unittest.main()

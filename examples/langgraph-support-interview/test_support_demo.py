"""Edge-case tests for the support demo. Run: uv run --locked python -m unittest test_support_demo.py"""

import unittest

from langsmith import tracing_context

from support_demo import FAQ, SupportService, UserContext, make_support_graph


class InvalidConfidenceTests(unittest.TestCase):
    def _route(self, confidence):
        def classifier(_question: str):
            return "faq", confidence

        graph = make_support_graph(classifier=classifier)
        return graph.invoke(
            {"messages": [], "question": "What is your return policy?"},
            {"configurable": {"thread_id": "conf-" + repr(confidence)}},
            context=UserContext("alice"),
        )

    def test_invalid_confidence_goes_to_human_review(self):
        with tracing_context(enabled=False):
            for confidence in (float("nan"), float("inf"), float("-inf"), -0.1, 1.1, 2.0, "0.9", True, None):
                with self.subTest(confidence=confidence):
                    out = self._route(confidence)
                    self.assertIn("__interrupt__", out)
                    self.assertEqual(out["__interrupt__"][0].value["reason"], "invalid classifier confidence")
                    self.assertNotEqual(out.get("answer"), FAQ)

    def test_valid_confidence_still_answers_faq(self):
        with tracing_context(enabled=False):
            out = self._route(0.95)
            self.assertEqual(out["answer"], FAQ)


class EmptyReviewerReplyTests(unittest.TestCase):
    def test_empty_reply_keeps_case_escalated(self):
        with tracing_context(enabled=False):
            service = SupportService()
            alice = UserContext("alice")
            reviewer = UserContext("support-1", is_reviewer=True)
            paused = service.ask(alice, "review-1", "Something weird happened.")
            self.assertIn("__interrupt__", paused)

            for reply in ("", "   ", "\n\t"):
                with self.subTest(reply=reply):
                    with self.assertRaises(ValueError):
                        service.resolve(reviewer, "review-1", reply)
                    self.assertTrue(service.graph.get_state(service._config("review-1")).next)

            resumed = service.resolve(reviewer, "review-1", "A support specialist has checked your case.")
            self.assertEqual(resumed["answer"], "A support specialist has checked your case.")


if __name__ == "__main__":
    unittest.main()

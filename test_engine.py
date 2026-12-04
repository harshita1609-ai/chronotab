import unittest

from engine import BrowserEngine, DEFAULT_HOME_PAGE


class TestBrowserEngine(unittest.TestCase):
    def setUp(self) -> None:
        self.engine = BrowserEngine()

    def test_initial_state_and_consistency(self) -> None:
        state = self.engine.get_state()
        self.assertEqual(len(state["tabs"]), 1)
        self.assertEqual(state["active_tab"]["current_page"], DEFAULT_HOME_PAGE)
        self.assertTrue(state["consistency"]["passed"])
        self.assertEqual(state["consistency"]["passed_count"], 6)

    def test_visit_back_forward_and_replace_forward_history(self) -> None:
        self.engine.visit("python.org")
        self.engine.visit("docs.python.org")
        self.engine.visit("pypi.org")

        back1 = self.engine.back()
        self.assertEqual(back1["active_tab"]["current_page"], "https://docs.python.org")

        back2 = self.engine.back()
        self.assertEqual(back2["active_tab"]["current_page"], "https://python.org")


        visited = self.engine.visit("flask.palletsprojects.com")
        self.assertEqual(
            visited["active_tab"]["history"],
            [DEFAULT_HOME_PAGE, "https://python.org", "https://flask.palletsprojects.com"],
        )
        self.assertEqual(visited["active_tab"]["forward_stack"], [])
        self.assertEqual(
            visited["replaced_forward"],
            ["https://docs.python.org", "https://pypi.org"],
        )
        self.assertTrue(visited["consistency"]["passed"])


        fwd = self.engine.forward()
        self.assertEqual(fwd["message_type"], "warning")
        self.assertTrue(fwd["consistency"]["passed"])

    def test_tab_open_switch_cycle_and_close(self) -> None:
        self.engine.visit("python.org")
        self.engine.open_tab("github.com")
        self.engine.open_tab("news.ycombinator.com")

        state = self.engine.get_state()
        self.assertEqual(len(state["tabs"]), 3)
        self.assertEqual(state["active_tab_id"], 3)


        cycled = self.engine.cycle_tab("next")
        self.assertEqual(cycled["active_tab_id"], 1)
        self.assertEqual(cycled["active_tab"]["current_page"], "https://python.org")


        cycled_prev = self.engine.cycle_tab("prev")
        self.assertEqual(cycled_prev["active_tab_id"], 3)


        switched = self.engine.switch_tab(2)
        self.assertEqual(switched["active_tab_id"], 2)
        self.assertEqual(switched["active_tab"]["current_page"], "https://github.com")


        closed = self.engine.close_tab(2)
        self.assertEqual(len(closed["tabs"]), 2)
        self.assertTrue(closed["consistency"]["passed"])

    def test_edge_cases_do_not_break_consistency(self) -> None:

        res_back = self.engine.back()
        self.assertEqual(res_back["message_type"], "warning")


        res_fwd = self.engine.forward()
        self.assertEqual(res_fwd["message_type"], "warning")


        res_empty = self.engine.visit("   ")
        self.assertEqual(res_empty["message_type"], "warning")


        res_spaces = self.engine.visit("bad url.com")
        self.assertEqual(res_spaces["message_type"], "warning")


        res_bad_tab = self.engine.switch_tab(999)
        self.assertEqual(res_bad_tab["message_type"], "warning")


        res_close_last = self.engine.close_tab(1)
        self.assertEqual(res_close_last["message_type"], "warning")


        final_state = self.engine.get_state()
        self.assertTrue(final_state["consistency"]["passed"])
        self.assertEqual(len(final_state["tabs"]), 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)

import unittest
from startup_copilot.engine import MODES, build_prompt, result_to_markdown

class StartupPilotEngineTests(unittest.TestCase):
    def test_all_modes_have_copy_ready_prompts(self):
        context = {"idea_or_problem": "A scheduling tool for local clinics", "country_or_market": "India"}
        for mode in MODES:
            with self.subTest(mode=mode):
                prompt = build_prompt(mode, context)
                self.assertIn(mode, prompt)
                self.assertIn("evidence", prompt.lower())
                self.assertIn("scheduling tool", prompt)

    def test_revenue_hunter_workflow_is_available(self):
        prompt = build_prompt("Revenue Opportunity Hunter", {
            "idea_or_problem": "I want a low-budget path to first revenue",
            "budget": "₹0",
            "time_available_per_week": "10 hours",
        })
        self.assertIn("Revenue Opportunity Hunter", prompt)
        self.assertIn("willingness", prompt.lower())
        self.assertIn("30_day_revenue_experiment", prompt)

    def test_unknown_mode_is_rejected(self):
        with self.assertRaises(ValueError):
            build_prompt("Magic funding", {})

    def test_markdown_export_contains_summary(self):
        output = result_to_markdown({"executive_summary": "Test summary", "next_3_actions": ["Interview five users"]})
        self.assertIn("# StartupPilot AI", output)
        self.assertIn("Test summary", output)
        self.assertIn("Interview five users", output)

if __name__ == "__main__":
    unittest.main()

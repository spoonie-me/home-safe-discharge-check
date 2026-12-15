"""Local QA for deterministic checks; run with python3 -m unittest -v."""
import importlib.util
import json
import pathlib
import unittest

PATH = pathlib.Path(__file__).with_name("server.py")
spec = importlib.util.spec_from_file_location("home_safe_server", PATH)
server = importlib.util.module_from_spec(spec)
spec.loader.exec_module(server)

NOTES = "Follow-up with the clinic in three days. Please arrange a ride home today."
NEEDS = "I do not have a ride today. My daughter can visit after work."

def complete_review():
    fields = {
        "transport": ("unclear", "The ride plan conflicts with the stated need.", [{"source": "discharge_notes", "quote": "Please arrange a ride home today."}, {"source": "home_needs", "quote": "I do not have a ride today."}]),
        "home_access": ("not_stated", "Home access details are not stated in the sources.", []),
        "equipment": ("not_stated", "Equipment needs are not stated in the sources.", []),
        "caregiver": ("addressed", "A daughter can visit after work.", [{"source": "home_needs", "quote": "My daughter can visit after work."}]),
        "food": ("not_stated", "Food access is not stated in the sources.", []),
        "follow_up": ("addressed", "Clinic follow-up is scheduled in three days.", [{"source": "discharge_notes", "quote": "Follow-up with the clinic in three days."}]),
    }
    return {"logistics": [{"field": k, "status": v[0], "detail": v[1], "evidence": v[2]} for k,v in fields.items()], "questions": [{"text": "Who will arrange the ride?", "evidence": [{"source": "discharge_notes", "quote": "Please arrange a ride home today."}]}], "tasks": [{"text": "Confirm who will arrange the ride.", "owner": "care_team", "when": "unclear", "evidence": [{"source": "discharge_notes", "quote": "Please arrange a ride home today."}]}]}

class HomeSafeChecks(unittest.TestCase):
    def setUp(self):
        server.SESSION["sources"] = {"discharge_notes": NOTES, "home_needs": NEEDS}

    def test_complete_source_grounded_review_passes(self):
        result = server.validate(complete_review())
        self.assertEqual("passed", result["source_check"])

    def test_fabricated_quote_fails(self):
        review = complete_review()
        review["questions"][0]["evidence"][0]["quote"] = "The taxi is confirmed for tomorrow morning."
        self.assertEqual("issues_found", server.validate(review)["source_check"])

    def test_missing_category_fails(self):
        review = complete_review()
        review["logistics"] = [x for x in review["logistics"] if x["field"] != "food"]
        self.assertEqual("issues_found", server.validate(review)["source_check"])

    def test_unapproved_task_owner_fails(self):
        review = complete_review()
        review["tasks"][0]["owner"] = "nurse"
        self.assertEqual("issues_found", server.validate(review)["source_check"])

    def test_mcp_lists_both_tools(self):
        result = server.handle({"method": "tools/list"})
        self.assertEqual({"prepare_discharge_review", "check_discharge_review"}, {x["name"] for x in result["tools"]})

    def test_prepare_limits_oversized_input(self):
        with self.assertRaises(ValueError):
            server.handle({"method": "tools/call", "params": {"name": "prepare_discharge_review", "arguments": {"discharge_notes": "x" * 20001, "home_needs": ""}}})

if __name__ == "__main__":
    unittest.main()

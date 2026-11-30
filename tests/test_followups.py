import json
import pathlib
import sys
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import followups as f  # noqa: E402

SESSION = json.loads((ROOT / "fixtures" / "synthetic-session.json").read_text())


def one(text, role="user", others=("other",)):
    tr = [{"relativeMs": 0, "role": role, "text": text}] + [{"relativeMs": 1, "role": o, "text": "ok"} for o in others]
    return f.extract({"transcript": tr})


class Extract(unittest.TestCase):
    def test_commitment_keeps_speaker_and_due(self):
        t = one("I'll send the files by Wednesday.")[0]
        self.assertEqual((t["kind"], t["owner"], t["due"]), ("commitment", "user", "by Wednesday"))

    def test_request_goes_to_the_other_speaker(self):
        t = one("Can you update the runbook?", role="other", others=("user",))[0]
        self.assertEqual((t["kind"], t["owner"]), ("request", "user"))

    def test_open_question_has_no_owner(self):
        t = one("Do we need approval from finance?")[0]
        self.assertEqual((t["kind"], t["owner"]), ("open_question", None))

    def test_small_talk_is_ignored(self):
        self.assertEqual(one("Sounds good, thanks."), [])

    def test_fixture_finds_all_seven_expected_items(self):
        kinds = [t["kind"] for t in f.extract(SESSION)]
        self.assertEqual(kinds.count("commitment"), 5)
        self.assertEqual(kinds.count("request"), 1)
        self.assertEqual(kinds.count("open_question"), 1)

    def test_checked_in_output_is_current(self):
        want = (ROOT / "fixtures" / "expected-followups.md").read_text().rstrip("\n")
        self.assertEqual(f.render(SESSION, f.extract(SESSION)).rstrip("\n"), want)


class Load(unittest.TestCase):
    def test_unwraps_rpc_envelope(self):
        self.assertIn("transcript", f.load(json.dumps({"json": SESSION})))

    def test_missing_transcript_is_an_error(self):
        with self.assertRaises(ValueError):
            f.load(json.dumps({"id": "x", "state": "ongoing"}))


if __name__ == "__main__":
    unittest.main()

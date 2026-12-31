import copy
import itertools
import json
import unittest
from local_demo import A, B, C, CONTRACT, UserError, args_for, example, load, replay, ROOT


class SpotWindowTests(unittest.TestCase):
    def setUp(self):
        self.ex = copy.deepcopy(example)
        self.c, self.msg, self.ai, self.m = load(self.ex["contract"], "items")
        self.ai.first = self.ex["labels"]
        self.data = self.ex["inputs"]

    def state(self):
        return getattr(self.c, self.ex["view"])(0)

    def step(self, n):
        step = self.ex["steps"][n]
        self.msg.sender_address = {"owner": A, "peer": B, "guest": C}[step["actor"]]
        return getattr(self.c, step["method"])(*args_for(step, self.state() if n else {}, self.ex))

    def test_maximum_scripts_and_window(self):
        clips = [{"seconds": 3600, "script": '"' * 338 + str(i).zfill(2)} for i in range(12)]
        self.data["reel"] = {"clips": clips, "window": 86400, "limit": 86400}
        self.ai.first = {"C" + str(i): "PROMO" for i in range(12)}
        self.step(0)
        result = self.step(1)
        self.assertEqual(result["maximum_peak"]["seconds"], 86400)
        self.assertEqual(json.loads(self.ai.prompts[0].split("\nROWS=")[1])["C11"], clips[-1]["script"])

    def test_reproducible_walkthrough(self):
        proof = replay()
        saved = json.loads((ROOT / "evidence/local-demo.json").read_text("utf-8"))
        self.assertEqual(self.m.encode(proof), self.m.encode(saved))

    def test_malformed_and_missing_ballots_never_commit(self):
        for n in range(1):
            self.step(n)
        before = self.state()
        for value in ({}, dict(self.ex["labels"], extra="OTHER"), [], "{}", '{"a":2,"a":3}',
                      {k: False for k in self.ex["labels"]}, {k: "invented" for k in self.ex["labels"]}):
            self.ai.first = value
            with self.assertRaises(UserError):
                self.step(1)
            self.assertEqual(self.state(), before)

    def test_validator_rebuilds_labels_and_commitment(self):
        for n in range(1):
            self.step(n)
        before = self.state()
        self.ai.second = dict(self.ai.first)
        self.ai.second["C1"] = "PROMO"
        with self.assertRaises(AssertionError):
            self.step(1)
        self.ai.second = None
        for field in ("binding", "prompt_sha256", "prompt_bytes"):
            self.ai.mutate = lambda r: {**r, field: "altered"}
            with self.assertRaises(AssertionError):
                self.step(1)
        self.assertEqual(self.state(), before)

    def test_complete_prompt_or_reject_before_model_call(self):
        with self.assertRaises(UserError):
            self.m.ballot("x", "", {"r": "x" * 12288}, ["A"])
        self.assertEqual(self.ai.prompts, [])
        self.assertRaises(UserError, self.m.text, "é" * 6, 10)
        self.assertRaises(UserError, self.m.decode, '{"x":{"a":1,"a":2}}')

    def test_seam_is_included_and_reorder_costs_no_new_vote(self):
        self.step(0)
        self.assertEqual(self.step(1)["maximum_peak"]["seconds"], 21)
        self.assertNotIn("seconds", self.ai.prompts[0])
        self.assertNotIn("limit", self.ai.prompts[0])
        preview = self.c.preview(0, json.dumps(self.data["order"]))
        result = self.step(2)
        self.assertEqual(result, preview)
        self.assertEqual(len(self.ai.prompts), 2)
        self.assertEqual(self.c.playlist(0, result["layout_hash"])[2], self.data["reel"]["clips"][3])
        self.assertRaises(UserError, self.step, 2)

    def test_uncertain_only_blocks_when_it_matters(self):
        self.ai.first["C3"] = "UNCLEAR"
        self.step(0)
        original = self.step(1)
        self.assertEqual(original["decision"], "REVIEW")
        self.msg.sender_address = A
        self.assertRaises(UserError, self.c.release, 0, self.state()["assessment_hash"], "[0,1,2,3]")
        self.assertEqual(self.step(2)["decision"], "CLEAR")

    def test_release_requires_owner_and_full_permutation(self):
        self.step(0)
        self.assertRaises(UserError, self.c.attest, 0, self.state()["reel_hash"])
        self.step(1)
        pin = self.state()["assessment_hash"]
        self.assertRaises(UserError, self.c.release, 0, pin, "[0,1,3,2]")
        for raw in ("[0,1,2]", "[0,1,1,3]", "[false,1,2,3]", "[0,1,2,4]"):
            self.assertRaises(UserError, self.c.preview, 0, raw)
        self.msg.sender_address = A
        self.assertRaises(UserError, self.c.release, 0, "stale", "[0,1,3,2]")
        self.assertRaises(UserError, self.c.release, 0, pin, "[0,1,2,3]")

    def test_exact_boundary_and_multiple_periods(self):
        self.data["reel"].update(window=162, limit=42)
        self.step(0)
        original = self.step(1)
        self.assertEqual(original["decision"], "CLEAR")
        self.assertEqual(original["maximum_peak"], {"start": 0, "end_unwrapped": 162, "seconds": 42})
        self.assertEqual(self.m.peak([3, 5], [True, False], 19)["seconds"], 9)

    def test_zero_duration_and_out_of_range_limit(self):
        self.data["reel"]["limit"] = 31
        self.assertRaises(UserError, self.step, 0)
        self.data["reel"]["limit"] = 15
        self.data["reel"]["clips"][1]["seconds"] = 0
        self.assertRaises(UserError, self.step, 0)

    def test_every_short_reel_against_expanded_clock(self):
        for times in itertools.product(range(1, 4), repeat=3):
            for flags in itertools.product((0, 1), repeat=3):
                ticks = [f for n, f in zip(times, flags) for _ in range(n)]
                for width in range(1, 2*len(ticks) + 2):
                    sums = [sum((ticks * 4)[i:i+width]) for i in range(len(ticks))]
                    peak = self.m.peak(times, flags, width)
                    self.assertEqual((peak["seconds"], peak["start"]), (max(sums), sums.index(max(sums))))


if __name__ == "__main__":
    unittest.main()

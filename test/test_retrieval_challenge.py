import unittest
from research.local_rag import ROOT,load_corpus
from research.retrieval_benchmark import load_cases
from research.retrieval_challenge import challenge,summarize

class ChallengeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus=load_corpus(ROOT/"research/data/evidence-operator-v3.json")
        cls.cases,_=load_cases(cls.corpus,ROOT/"research/data/retrieval-challenge-v1.json")
    def test_frozen_challenge_and_metrics(self):
        self.assertEqual(len(self.corpus["entries"]),18)
        self.assertEqual(len(self.cases),28)
        r=challenge(self.corpus,self.cases)["bm25"]
        self.assertEqual(r["overall"]["positive_cases"],14)
        self.assertEqual(r["overall"]["negative_cases"],14)
        self.assertEqual(r["by_language"]["ar"]["cases"],14)
        self.assertEqual(r["by_language"]["en"]["cases"],14)
        self.assertEqual(r["by_category"]["underspecified"]["negative_cases"],4)
        self.assertGreater(r["overall"]["no_match_false_positive_rate"],0)
        self.assertTrue(all(set(c["ranking"])<={e["id"] for e in self.corpus["entries"]} for c in r["cases"]))
        print("Hard-negative BM25 challenge:",r["overall"])
        print("Challenge by language:",r["by_language"])
    def test_category_consistency(self):
        with self.assertRaises(ValueError):
            challenge(self.corpus,[dict(self.cases[0],category="underspecified")])
    def test_empty_aggregation(self):
        self.assertIsNone(summarize([])["candidate_return_rate"])
        self.assertIsNone(summarize([])["returned_precision"])
if __name__=="__main__":unittest.main()

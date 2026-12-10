import unittest
from research.local_rag import load_corpus
from research.hybrid_retrieval import HybridIndex,rrf,vector
from research.retrieval_benchmark import load_cases,evaluate,metrics
def axis(i):return [1 if j==i else 0 for j in range(384)]
class HybridTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.corpus=load_corpus()
    def test_rank_fusion(self):
        self.assertEqual(rrf(["a","b"],["c","b"]),["b","a","c"])
        with self.assertRaises(ValueError):rrf(["a","a"])
    def test_vector_validation(self):
        for v in ([0]*384,[float("nan")]*384,[1]*383):
            with self.assertRaises(ValueError):vector(v)
    def test_semantic_fixture_topic_and_no_match(self):
        def embed(items):
            return [axis(0 if "Heat and health" in s or "الحرارة والصحة" in s or s.startswith("query:") else 1) for s in items]
        idx=HybridIndex(self.corpus,embed)
        self.assertEqual(idx.rank("warm conditions","heat",threshold=.9)["semantic"],["who-heat"])
        self.assertEqual(idx.rank("warm conditions","air",threshold=.9)["semantic"],[])
        self.assertEqual(idx.rank("what is the","heat",threshold=.9)["hybrid"],[])
        with self.assertRaises(ValueError):idx.rank("heat","heat")
    def test_extended_operator_corpus(self):
        from research.local_rag import ROOT, retrieve
        corpus=load_corpus(ROOT/"research/data/evidence-extended.json")
        self.assertEqual(len(corpus["entries"]),14)
        self.assertEqual(len(self.corpus["entries"]),11)
        self.assertIn("usgs-lst",[e["id"] for e in retrieve(corpus,"surface temperature","satellite")])
        with self.assertRaises(ValueError):load_cases(corpus)
    def test_benchmark(self):
        cases,_=load_cases(self.corpus)
        self.assertEqual(len(cases),28)
        report=evaluate(HybridIndex(self.corpus),cases)
        self.assertEqual(set(report),{"bm25"})
        self.assertEqual(report["bm25"]["overall"]["positive_cases"],22)
        self.assertEqual(report["bm25"]["overall"]["negative_cases"],6)
        self.assertEqual(metrics(["x","y"],["y"],3)["reciprocal_rank"],.5)
        print("Editorial BM25 baseline:",report["bm25"]["overall"])
if __name__=="__main__":unittest.main()

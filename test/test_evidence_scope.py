import unittest
from research.local_rag import ROOT,load_corpus
from research.evidence_scope import scope,DATA_MODES
from research.retrieval_benchmark import load_cases

class ScopeTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.corpus=load_corpus(ROOT/"research/data/evidence-operator-v3.json")
    def req(self,mode,topic="heat",language="en",**fields):
        return {"schema":"chi.research-request.v1","index_version":self.corpus["version"],"mode":mode,"topic":topic,"language":language,**fields}
    def test_discovery_never_claims_answer(self):
        cases,_=load_cases(self.corpus,ROOT/"research/data/retrieval-challenge-v1.json")
        for case in cases:
            with self.subTest(case=case["id"]):
                result=scope(self.corpus,self.req("discovery",case["topic"],case["language"],query=case["query"]))
                self.assertFalse(result["answer_generated"])
                self.assertEqual(result["sources"],[])
                self.assertIn(result["status"],("related-candidates-only","no-match"))
                self.assertNotIn("query",result)
    def test_explicit_curated_reference(self):
        result=scope(self.corpus,self.req("curated-reference",source_id="nws-index"))
        self.assertEqual(result["status"],"curated-reference-only")
        self.assertEqual(result["sources"][0]["summary"],next(e["summary"] for e in self.corpus["entries"] if e["id"]=="nws-index"))
        self.assertFalse(result["answer_generated"])
        result=scope(self.corpus,self.req("curated-reference","air",source_id="nws-index"))
        self.assertEqual(result["status"],"abstained")
        self.assertEqual(result["sources"],[])
        with self.assertRaises(ValueError):scope(self.corpus,self.req("curated-reference",source_id="nws-index",query="estimate a local measurement"))
    def test_all_data_dependent_modes_abstain(self):
        for mode,required in DATA_MODES.items():
            for lang in ("ar","en"):
                r=scope(self.corpus,self.req(mode,language=lang))
                self.assertEqual(r["status"],"abstained")
                self.assertFalse(r["answer_generated"])
                self.assertEqual(r["required_inputs"],list(required))
                self.assertEqual(r["sources"],[])
        with self.assertRaises(ValueError):scope(self.corpus,self.req("local-observation",temperature=40))
    def test_new_contract_edge_cases(self):
        for q in ("current ozone at the harbor","هل القياس ده من محطة حقيقية؟","what is the official warning here","zzznomatch"):
            result=scope(self.corpus,self.req("discovery","air",query=q))
            self.assertFalse(result["answer_generated"])
            self.assertEqual(result["sources"],[])
        for changes in ({"index_version":"old"},{"mode":"generate"},{"language":"fr"},{"topic":"unknown"},{"role":"admin"}):
            req=self.req("discovery",query="heat index");req.update(changes)
            with self.assertRaises(ValueError):scope(self.corpus,req)
if __name__=="__main__":unittest.main()

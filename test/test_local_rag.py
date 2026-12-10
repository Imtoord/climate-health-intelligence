import json
import unittest
from copy import deepcopy
from research.local_rag import load_corpus, retrieve, brief, normalize

def answer(ids,**extra):
    return {"done":True,"done_reason":"stop","message":{"role":"assistant","content":json.dumps({"source_ids":ids,**extra})}}

class LocalRAGTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):cls.corpus=load_corpus()
    def test_bilingual_retrieval(self):
        self.assertEqual(normalize("إِنْذَار"),"انذار")
        for topic,query,expected in [
            ("heat","heat index","nws-index"),("air","جودة الهواء","who-air"),
            ("population","WorldPop","worldpop-grid"),("satellite","NDVI","usgs-qa"),
            ("forecast","ensemble","openmeteo-ensemble"),("data","NASA","nasa-power")]:
            with self.subTest(topic=topic,query=query):
                self.assertIn(expected,[e["id"] for e in retrieve(self.corpus,query,topic)])
    def test_no_match_and_bounded_queries(self):
        for q in ("","what is the","zzzxqnonexistent"):
            p=brief(self.corpus,q,"heat",model="qwen3:4b",transport=lambda _:self.fail("Unexpected model call"))
            self.assertEqual(p["status"],"no-match")
            self.assertEqual(p["sources"],[])
        with self.assertRaises(ValueError):retrieve(self.corpus,"x"*161,"heat")
        with self.assertRaises(ValueError):retrieve(self.corpus,"heat","unknown")
    def test_model_selection_grounded_and_no_query_in_export(self):
        def transport(req):
            self.assertEqual(req["stream"],False)
            self.assertEqual(req["format"]["properties"]["source_ids"]["items"]["enum"],["who-air"])
            self.assertNotIn("tools",req)
            return answer(["who-air"])
        p=brief(self.corpus,"جودة الهواء","air","ar","qwen3:4b",transport)
        self.assertEqual(p["method"],"bm25-local-model-selection")
        self.assertEqual(p["review_status"],"human-review-required")
        self.assertEqual(p["sources"][0]["summary"],next(e["summary"] for e in self.corpus["entries"] if e["id"]=="who-air"))
        self.assertNotIn("query",p)
        self.assertEqual(len(p["index_sha256"]),64)
    def test_invalid_model_output_abstains(self):
        for response in (answer(["fake"]),answer(["who-air","who-air"]),answer(["who-air"],claim="invented"),{"done":False},answer([{}])):
            with self.subTest(response=response):
                p=brief(self.corpus,"air pollution","air",model="qwen3:4b",transport=lambda _:response)
                self.assertEqual(p["method"],"model-unavailable-or-invalid")
                self.assertEqual(p["sources"],[])
        p=brief(self.corpus,"air pollution","air",model="qwen3:4b",transport=lambda _:answer([]))
        self.assertEqual(p["method"],"bm25-local-model-selection")
        self.assertEqual(p["status"],"no-match")
    def test_corpus_source_validation(self):
        d=deepcopy(self.corpus);d["entries"][0]["url"]="https://www.who.int.evil.invalid"
        with self.assertRaises(ValueError):retrieve(d,"heat","heat")
        with self.assertRaises(ValueError):brief(self.corpus,"heat","heat",model="remote:unknown")
if __name__=="__main__":unittest.main()

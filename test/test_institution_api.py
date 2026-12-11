"""Synthetic end-to-end request boundary, no HTTP listener or live IdP."""
import json
import sys
import time
import unittest
from pathlib import Path
from urllib.parse import parse_qs,urlsplit,urlencode
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"services/data-platform"))
import jwt
from jwt.algorithms import RSAAlgorithm
from cryptography.hazmat.primitives.asymmetric import rsa
from institution_auth import AccessTokenVerifier
from institution_access import AccessDenied,TrustedIdentity
from institution_sessions import SessionStore,challenge
from institution_oidc import KeycloakAdapter
from institution_api import InstitutionAPI,Request

ISSUER="https://issuer.invalid/realms/chi"
ORIGIN="https://chi.invalid"
CLIENT="chi-web"
AUD="chi-api"
ORG="10000000-0000-0000-0000-000000000001"
PATH="/institution/organizations/"+ORG+"/drafts"

class APITests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        jwk=json.loads(RSAAlgorithm.to_jwk(cls.key.public_key()))
        jwk.update(kid="fixture",alg="RS256",use="sig")
        cls.verifier=AccessTokenVerifier(ISSUER,AUD,CLIENT,{"keys":[jwk]})
    def setUp(self):
        self.calls=[]
        self.query=None
        self.adapter=KeycloakAdapter(ISSUER,ORIGIN,CLIENT,"synthetic-secret",self.transport)
        self.sessions=SessionStore(self.verifier,ORIGIN)
        self.api=InstitutionAPI(self.adapter,self.sessions,None,"fixture-version",self.read,self.write)
    def transport(self,url,body):
        self.assertEqual(url,ISSUER+"/protocol/openid-connect/token")
        args=parse_qs(body.decode())
        self.assertEqual(args["redirect_uri"],[ORIGIN+"/institution/callback"])
        self.assertEqual(args["client_id"],[CLIENT])
        self.assertEqual(args["client_secret"],["synthetic-secret"])
        self.assertEqual(args["code"],["fixture-code"])
        self.assertEqual(challenge(args["code_verifier"][0]),self.query["code_challenge"][0])
        self.calls.append("exchange")
        now=int(time.time())
        a=dict(iss=ISSUER,sub="fixture-user",aud=AUD,azp=CLIENT,typ="Bearer",iat=now-1,exp=now+120,scope="openid chi-institution")
        i=dict(iss=ISSUER,sub="fixture-user",aud=CLIENT,typ="ID",iat=now-1,exp=now+120,nonce=self.query["nonce"][0])
        sign=lambda c:jwt.encode(c,self.key,algorithm="RS256",headers={"kid":"fixture"})
        return json.dumps(dict(token_type="Bearer",access_token=sign(a),id_token=sign(i),refresh_token="ignored-fixture")).encode()
    def read(self,connect,identity,org):
        self.assertEqual(identity,TrustedIdentity(ISSUER,"fixture-user"))
        if org!=ORG:raise AccessDenied("Membership required")
        self.calls.append("read")
        return []
    def write(self,connect,identity,org,topic,version):
        self.assertEqual(identity,TrustedIdentity(ISSUER,"fixture-user"))
        if org!=ORG:raise AccessDenied("Membership required")
        self.calls.append("write")
        return {"topic":topic,"evidence_version":version,"status":"human-review-required"}
    def begin(self):
        r=self.api.handle(Request("POST","/institution/login",origin=ORIGIN))
        self.assertEqual(r.status,303)
        headers=dict(r.headers)
        self.query=parse_qs(urlsplit(headers["Location"]).query)
        self.assertEqual(self.query["code_challenge_method"],["S256"])
        self.assertEqual(self.query["scope"],["openid chi-institution"])
        self.assertNotIn("synthetic-secret",headers["Location"])
        cookie=headers["Set-Cookie"].split(";",1)[0]
        q=urlencode({"code":"fixture-code","state":self.query["state"][0],"iss":ISSUER})
        return cookie,q
    def login(self):
        cookie,q=self.begin()
        request=Request("GET","/institution/callback",query=q,cookie=cookie)
        r=self.api.handle(request)
        self.assertEqual(r.status,200)
        self.assertEqual(dict(r.headers)["Cache-Control"],"no-store")
        body=json.loads(r.body)
        self.assertEqual(set(body),{"status","csrf"})
        self.assertEqual(self.api.handle(request).status,403)
        self.assertEqual(self.calls.count("exchange"),1)
        return [v.split(";",1)[0] for k,v in r.headers if k=="Set-Cookie" and v.startswith("__Host-chi-session=")][0],body["csrf"]
    def test_login_drafts_logout(self):
        cookie,csrf=self.login()
        self.assertEqual(self.api.handle(Request("GET",PATH,cookie=cookie)).status,200)
        r=self.api.handle(Request("POST",PATH,cookie=cookie,origin=ORIGIN,csrf=csrf,content_type="application/json",body=b'{"topic":"heat"}'))
        self.assertEqual(r.status,201)
        self.assertEqual(json.loads(r.body)["draft"]["evidence_version"],"fixture-version")
        self.assertEqual(self.api.handle(Request("POST","/institution/logout",cookie=cookie,origin=ORIGIN,csrf=csrf)).status,200)
        self.assertEqual(self.api.handle(Request("GET",PATH,cookie=cookie)).status,403)
    def test_denials(self):
        self.assertEqual(self.api.handle(Request("POST","/institution/login",origin="https://other.invalid")).status,403)
        self.assertEqual(self.api.handle(Request("GET",PATH)).status,403)
        cookie,csrf=self.login()
        self.assertEqual(self.api.handle(Request("GET",PATH,cookie=cookie+"; "+cookie)).status,403)
        self.assertEqual(self.api.handle(Request("GET",PATH.replace(ORG,ORG[:-1]+"2"),cookie=cookie)).status,403)
        for body in (b'{"topic":"heat","role":"admin"}',b'{"topic":"air","topic":"heat"}',b'{"topic":[]}',b'{"topic":"unknown"}'):
            self.assertEqual(self.api.handle(Request("POST",PATH,cookie=cookie,origin=ORIGIN,csrf=csrf,content_type="application/json",body=body)).status,400)
        self.assertEqual(self.api.handle(Request("POST",PATH,cookie=cookie,origin=ORIGIN,csrf="bad",content_type="application/json",body=b'{"topic":"heat"}')).status,403)
        self.assertNotIn("write",self.calls)
    def test_callback_rejects_wrong_issuer_and_duplicate_fields(self):
        cookie,q=self.begin()
        for query in (q+"&code=duplicate",q.replace("issuer.invalid","other.invalid"),q+"&access_token=forbidden"):
            self.assertEqual(self.api.handle(Request("GET","/institution/callback",query=query,cookie=cookie)).status,403)
        self.assertNotIn("exchange",self.calls)
    def test_exchange_rejects_malformed_response(self):
        for body in (b'{}',b'{"token_type":"Bearer","token_type":"other"}',b'x'*65537):
            a=KeycloakAdapter(ISSUER,ORIGIN,CLIENT,"fixture",lambda *_:body)
            with self.assertRaises(AccessDenied):a.exchange("fixture-code","a"*43)
        with self.assertRaises(ValueError):KeycloakAdapter("http://issuer.invalid",ORIGIN,CLIENT,"fixture")
if __name__=="__main__":unittest.main()

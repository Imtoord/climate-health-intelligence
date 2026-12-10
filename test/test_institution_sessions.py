"""Synthetic signed OIDC callback and local session tests; no real IdP."""
import base64
import hashlib
import json
import sys
import time
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"services/data-platform"))
import jwt
from jwt.algorithms import RSAAlgorithm
from cryptography.hazmat.primitives.asymmetric import rsa
from institution_auth import AccessTokenVerifier
from institution_access import AccessDenied,TrustedIdentity
from institution_sessions import SessionStore,challenge,secret,session_cookie,login_cookie,clear_session_cookie,clear_login_cookie

ISSUER="https://issuer.invalid/realms/chi"
AUD="chi-api"
CLIENT="chi-web"
ORIGIN="https://chi.invalid"

class SessionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        jwk=json.loads(RSAAlgorithm.to_jwk(cls.key.public_key()))
        jwk.update(kid="fixture",alg="RS256",use="sig")
        cls.verifier=AccessTokenVerifier(ISSUER,AUD,CLIENT,{"keys":[jwk]})

    def setUp(self):
        self.now=int(time.time())
        self.store=SessionStore(self.verifier,ORIGIN,clock=lambda:self.now,capacity=2)

    def sign(self,c):
        return jwt.encode(c,self.key,algorithm="RS256",headers={"kid":"fixture"})

    def tokens(self,nonce,edit=None):
        a=dict(iss=ISSUER,sub="fixture-user",aud=AUD,azp=CLIENT,typ="Bearer",iat=self.now-1,exp=self.now+240,scope="openid chi-institution")
        access=self.sign(a)
        ah=base64.urlsafe_b64encode(hashlib.sha256(access.encode()).digest()[:16]).rstrip(b"=").decode()
        i=dict(iss=ISSUER,sub=a["sub"],aud=CLIENT,typ="ID",iat=self.now-1,exp=self.now+180,nonce=nonce,at_hash=ah)
        if edit:i.update(edit)
        return self.sign(i),access

    def login(self,edit=None):
        start=self.store.begin()
        def exchange(verifier):
            self.assertEqual(challenge(verifier),start.code_challenge)
            return self.tokens(start.nonce,edit)
        return start,self.store.complete(start.browser,start.state,exchange)

    def test_login_logout_and_csrf(self):
        start,s=self.login()
        self.assertNotEqual(s.session_id,start.browser)
        self.assertEqual(s.expires,self.now+180)
        self.assertEqual(self.store.authenticate(s.session_id),TrustedIdentity(ISSUER,"fixture-user"))
        for origin,csrf in [(ORIGIN,secret()),("https://other.invalid",s.csrf),(None,s.csrf)]:
            with self.assertRaises(AccessDenied):
                self.store.authenticate(s.session_id,mutation=True,origin=origin,csrf=csrf)
        self.assertEqual(self.store.authenticate(s.session_id,mutation=True,origin=ORIGIN,csrf=s.csrf).subject,"fixture-user")
        self.store.logout(s.session_id,origin=ORIGIN,csrf=s.csrf)
        with self.assertRaises(AccessDenied): self.store.authenticate(s.session_id)

    def test_replay_wrong_browser_and_state(self):
        start=self.store.begin()
        with self.assertRaises(AccessDenied):self.store.consume(secret(),start.state)
        with self.assertRaises(AccessDenied):self.store.consume(start.browser,secret())
        with self.assertRaises(AccessDenied):self.store.consume(start.browser,start.state)
        start,s=self.login()
        with self.assertRaises(AccessDenied):self.store.complete(start.browser,start.state,lambda _:self.tokens(start.nonce))

    def test_id_token_binding(self):
        for edit in [{"nonce":"wrong"},{"sub":"another"},{"aud":AUD},{"typ":"Bearer"},{"at_hash":"wrong"},{"exp":self.now-20},{"azp":"wrong"}]:
            with self.subTest(edit=edit),self.assertRaises(AccessDenied):self.login(edit)
        start=self.store.begin()
        id_token,access=self.tokens(start.nonce)
        with self.assertRaises(AccessDenied):self.verifier.verify_login(access,id_token,start.nonce)

    def test_expiration_and_capacity(self):
        start=self.store.begin();self.now+=120
        with self.assertRaises(AccessDenied):self.store.consume(start.browser,start.state)
        self.now=int(time.time());_,s=self.login()
        self.now+=120
        with self.assertRaises(AccessDenied):self.store.authenticate(s.session_id)
        self.now=int(time.time());_,s=self.login()
        self.now+=100;self.store.authenticate(s.session_id);self.now+=80
        with self.assertRaises(AccessDenied):self.store.authenticate(s.session_id)
        self.store.begin();self.store.begin()
        with self.assertRaises(AccessDenied):self.store.begin()

    def test_cookie_helpers(self):
        for value in [session_cookie(secret()),login_cookie(secret()),clear_session_cookie(),clear_login_cookie()]:
            self.assertIn("Secure",value);self.assertIn("HttpOnly",value);self.assertIn("Path=/",value);self.assertNotIn("Domain=",value)
        self.assertIn("SameSite=Strict",session_cookie(secret()))
        self.assertIn("SameSite=Lax",login_cookie(secret()))
        self.assertIn("Max-Age=0",clear_session_cookie())
        with self.assertRaises(AccessDenied):session_cookie("bad; Secure")
        with self.assertRaises(ValueError):SessionStore(self.verifier,"http://chi.invalid")

if __name__=="__main__":unittest.main()

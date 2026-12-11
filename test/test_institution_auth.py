"""Synthetic token fixtures; no real identity provider, keys or credentials."""
import sys
import time
import unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"services/data-platform"))
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from jwt.algorithms import RSAAlgorithm
import json
from institution_auth import AccessTokenVerifier
from institution_access import AccessDenied,TrustedIdentity

ISSUER="https://issuer.invalid/realms/chi"
AUD="chi-api"
CLIENT="chi-web"

class TokenTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        cls.other=rsa.generate_private_key(public_exponent=65537,key_size=2048)
        cls.jwk=json.loads(RSAAlgorithm.to_jwk(cls.key.public_key()))
        cls.jwk.update(kid="fixture",alg="RS256",use="sig")
        cls.verifier=AccessTokenVerifier(ISSUER,AUD,CLIENT,{"keys":[cls.jwk]})
    def claims(self):
        now=int(time.time())
        return dict(iss=ISSUER,sub="synthetic-subject",aud=[AUD],azp=CLIENT,typ="Bearer",iat=now-1,exp=now+120,scope="openid chi-institution")
    def token(self,claims=None,key=None,headers=None):
        return jwt.encode(self.claims() if claims is None else claims,self.key if key is None else key,algorithm="RS256",headers={"kid":"fixture",**(headers or {})})
    def test_valid(self):
        self.assertEqual(self.verifier.verify(self.token()),TrustedIdentity(ISSUER,"synthetic-subject"))
        claims=self.claims();claims["aud"]=AUD;claims["realm_access"]={"roles":["admin"]}
        identity=self.verifier.verify(self.token(claims))
        self.assertEqual(identity,TrustedIdentity(ISSUER,"synthetic-subject"))
        self.assertFalse(hasattr(identity,"roles"))
    def test_claims_rejected(self):
        now=int(time.time())
        for field,value in [("iss",ISSUER+"/other"),("aud",["other"]),("azp","other"),("typ","ID"),("typ","Refresh"),("sub",""),("scope","openid chi-institution-other"),("exp",now-20),("exp",now+600),("iat",now+30),("iat",str(now)),("nbf",now+60)]:
            with self.subTest(field=field,value=value):
                claims=self.claims();claims[field]=value
                with self.assertRaises(AccessDenied): self.verifier.verify(self.token(claims))
        for field in self.claims():
            claims=self.claims();del claims[field]
            with self.subTest(missing=field),self.assertRaises(AccessDenied):self.verifier.verify(self.token(claims))
    def test_signature_and_header_rejected(self):
        for token in [self.token(key=self.other),self.token(headers={"kid":"unknown"}),self.token(headers={"jku":"https://other.invalid/jwks"}),self.token(headers={"typ":"at+jwt"}),jwt.encode(self.claims(),"x"*32,algorithm="HS256",headers={"kid":"fixture"}),"a"*9000,"broken"]:
            with self.assertRaises(AccessDenied):self.verifier.verify(token)
    def test_configuration_and_rotation(self):
        for keys in [[],[self.jwk,self.jwk],[{**self.jwk,"d":"private"}],[{**self.jwk,"alg":"HS256"}]]:
            with self.assertRaises(ValueError):AccessTokenVerifier(ISSUER,AUD,CLIENT,{"keys":keys})
        with self.assertRaises(ValueError):AccessTokenVerifier("http://issuer.invalid",AUD,CLIENT,{"keys":[self.jwk]})
        with self.assertRaises(ValueError):AccessTokenVerifier(ISSUER,AUD,AUD,{"keys":[self.jwk]})
        other=json.loads(RSAAlgorithm.to_jwk(self.other.public_key()));other.update(kid="new",alg="RS256",use="sig")
        rotated=AccessTokenVerifier(ISSUER,AUD,CLIENT,{"keys":[self.jwk,other]})
        token=self.token(key=self.other,headers={"kid":"new"})
        self.assertEqual(rotated.verify(token).subject,"synthetic-subject")
        retired=AccessTokenVerifier(ISSUER,AUD,CLIENT,{"keys":[other]})
        with self.assertRaises(AccessDenied):retired.verify(self.token())

if __name__=="__main__":unittest.main()

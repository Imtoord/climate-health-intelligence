"""Offline access-token verifier for a deliberately narrow Keycloak profile.
No network discovery, session, token storage, or authorization from JWT role claims.
"""
import re
import base64
import hashlib
import hmac
from urllib.parse import urlsplit
import jwt
from cryptography.hazmat.primitives.asymmetric import rsa
from institution_access import AccessDenied, TrustedIdentity

KID = re.compile(r"^[A-Za-z0-9_.-]{1,128}$")
COMPACT = re.compile(r"^[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+\.[A-Za-z0-9_-]+$")
MAX_TOKEN = 8192
MAX_LIFETIME = 300

def label(v):
    return isinstance(v,str) and 1<=len(v)<=512 and v.strip()==v and bool(v) and not any(ord(c)<32 for c in v)

class AccessTokenVerifier:
    def __init__(self,issuer,audience,client_id,jwks):
        if not all(label(v) for v in (issuer,audience,client_id)) or audience==client_id:
            raise ValueError("Distinct API audience and authorized client required")
        u=urlsplit(issuer)
        if u.scheme!="https" or not u.hostname or u.username or u.password or u.query or u.fragment:
            raise ValueError("Configured HTTPS issuer required")
        if not isinstance(jwks,dict) or not isinstance(jwks.get("keys"),list) or not 1<=len(jwks["keys"])<=16:
            raise ValueError("Bounded trusted signing key set required")
        keys={}
        for entry in jwks["keys"]:
            if not isinstance(entry,dict) or entry.get("kty")!="RSA" or entry.get("alg")!="RS256" or entry.get("use")!="sig":
                raise ValueError("Only configured RSA signing keys accepted")
            kid=entry.get("kid")
            if not isinstance(kid,str) or not KID.fullmatch(kid) or kid in keys or any(k in entry for k in ("d","p","q","dp","dq","qi","oth")):
                raise ValueError("Invalid public key identity")
            if not all(isinstance(entry.get(k),str) and re.fullmatch(r"[A-Za-z0-9_-]+",entry[k]) and len(entry[k])<=1024 for k in ("n","e")):
                raise ValueError("Invalid RSA key")
            if "key_ops" in entry and entry["key_ops"]!=["verify"]:
                raise ValueError("Invalid signing key operations")
            key=jwt.PyJWK.from_dict({k:entry[k] for k in ("kty","n","e","kid","alg","use")},algorithm="RS256").key
            if not isinstance(key,rsa.RSAPublicKey) or not 2048<=key.key_size<=4096:
                raise ValueError("Unsupported RSA key size")
            keys[kid]=key
        self._issuer,self._audience,self._client=issuer,audience,client_id
        self._keys=keys

    def _verified_access_claims(self,token):
        try:
            if not isinstance(token,str) or len(token)>MAX_TOKEN or not COMPACT.fullmatch(token):
                raise ValueError()
            header=jwt.get_unverified_header(token)
            if set(header)!={"alg","kid","typ"} or header.get("alg")!="RS256" or header.get("typ")!="JWT" or not isinstance(header.get("kid"),str):
                raise ValueError()
            key=self._keys.get(header["kid"])
            if key is None:raise ValueError()
            claims=jwt.decode(token,key,algorithms=["RS256"],issuer=self._issuer,audience=self._audience,
                leeway=5,options={"require":["iss","sub","aud","azp","typ","iat","exp","scope"],"verify_signature":True,"verify_exp":True,"verify_iat":True,"verify_nbf":True})
            if claims["iss"]!=self._issuer or claims["azp"]!=self._client or claims["typ"]!="Bearer" or not label(claims["sub"]):
                raise ValueError()
            aud=claims["aud"]
            if not (aud==self._audience or isinstance(aud,list) and 1<=len(aud)<=16 and all(label(a) for a in aud) and self._audience in aud):
                raise ValueError()
            iat,exp=claims["iat"],claims["exp"]
            if type(iat) is not int or type(exp) is not int or not 0<exp-iat<=MAX_LIFETIME:
                raise ValueError()
            if "nbf" in claims and (type(claims["nbf"]) is not int or claims["nbf"]>=exp):
                raise ValueError()
            scope=claims["scope"]
            if not isinstance(scope,str) or len(scope)>2048 or "chi-institution" not in scope.split():
                raise ValueError()
            return claims
        except (jwt.PyJWTError,ValueError,TypeError,KeyError,OverflowError,AccessDenied):
            raise AccessDenied("Invalid access token") from None

    def verify(self,token):
        claims=self._verified_access_claims(token)
        return TrustedIdentity(claims["iss"],claims["sub"])

    def verify_login(self,id_token,access_token,expected_nonce):
        """Internal only: tokens from a future trusted authorization-code exchange."""
        try:
            access=self._verified_access_claims(access_token)
            if not isinstance(id_token,str) or len(id_token)>MAX_TOKEN or not COMPACT.fullmatch(id_token):
                raise ValueError()
            if not label(expected_nonce):raise ValueError()
            header=jwt.get_unverified_header(id_token)
            if set(header)!={"alg","kid","typ"} or header.get("alg")!="RS256" or header.get("typ")!="JWT" or not isinstance(header.get("kid"),str):
                raise ValueError()
            key=self._keys.get(header["kid"])
            if key is None:raise ValueError()
            claims=jwt.decode(id_token,key,algorithms=["RS256"],issuer=self._issuer,audience=self._client,
                leeway=5,options={"require":["iss","sub","aud","typ","iat","exp","nonce"],"verify_signature":True})
            if claims["typ"]!="ID" or claims["iss"]!=access["iss"] or claims["sub"]!=access["sub"] or not label(claims["sub"]):
                raise ValueError()
            if claims["aud"] not in (self._client,[self._client]) or claims.get("azp",self._client)!=self._client:
                raise ValueError()
            if not isinstance(claims["nonce"],str) or not hmac.compare_digest(claims["nonce"].encode(),expected_nonce.encode()):
                raise ValueError()
            iat,exp=claims["iat"],claims["exp"]
            if type(iat) is not int or type(exp) is not int or not 0<exp-iat<=MAX_LIFETIME:
                raise ValueError()
            if "nbf" in claims and (type(claims["nbf"]) is not int or claims["nbf"]>=exp):raise ValueError()
            if "at_hash" in claims:
                expected=base64.urlsafe_b64encode(hashlib.sha256(access_token.encode("ascii")).digest()[:16]).rstrip(b"=").decode()
                if not isinstance(claims["at_hash"],str) or not hmac.compare_digest(claims["at_hash"].encode(),expected.encode()):raise ValueError()
            return TrustedIdentity(claims["iss"],claims["sub"]),min(exp,access["exp"])
        except (jwt.PyJWTError,ValueError,TypeError,KeyError,OverflowError,AccessDenied):
            raise AccessDenied("Invalid login tokens") from None

"""Fixed-provider Keycloak adapter. Not mounted or enabled by default."""
import json
from urllib.parse import urlencode,urlsplit
from urllib.request import Request,build_opener,HTTPRedirectHandler
from institution_access import AccessDenied
from institution_sessions import digest

class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None

def unique_pairs(pairs):
    result={}
    for k,v in pairs:
        if k in result: raise ValueError("Duplicate JSON member")
        result[k]=v
    return result

def post_token(url,body):
    opener=build_opener(NoRedirect())
    req=Request(url,data=body,method="POST",headers={"Content-Type":"application/x-www-form-urlencoded","Accept":"application/json"})
    with opener.open(req,timeout=8) as response:
        if response.status!=200 or response.geturl()!=url or response.headers.get_content_type()!="application/json":
            raise ValueError("Invalid token response")
        raw=response.read(65537)
    if len(raw)>65536:raise ValueError("Oversized response")
    return raw

class KeycloakAdapter:
    def __init__(self,issuer,origin,client_id,client_secret,transport=post_token):
        for value in (issuer,origin):
            u=urlsplit(value)
            if u.scheme!="https" or not u.hostname or u.username or u.password or u.query or u.fragment or any(ord(c)<33 for c in value):
                raise ValueError("Configured HTTPS URLs required")
        if urlsplit(origin).path or issuer.endswith("/") or not urlsplit(issuer).path:
            raise ValueError("Exact origin and realm issuer required")
        for value in (client_id,client_secret):
            if not isinstance(value,str) or not 1<=len(value)<=512 or any(ord(c)<33 for c in value):
                raise ValueError("Configured client credentials required")
        self.issuer,self.origin,self.client_id=issuer,origin,client_id
        self._secret=client_secret
        self._transport=transport
        self.redirect_uri=origin+"/institution/callback"
        self.authorization_endpoint=issuer+"/protocol/openid-connect/auth"
        self.token_endpoint=issuer+"/protocol/openid-connect/token"

    def authorization_url(self,start):
        return self.authorization_endpoint+"?"+urlencode({"client_id":self.client_id,"redirect_uri":self.redirect_uri,
            "response_type":"code","scope":"openid chi-institution","state":start.state,"nonce":start.nonce,
            "code_challenge":start.code_challenge,"code_challenge_method":"S256","response_mode":"query"})

    def exchange(self,code,verifier):
        try:
            digest(verifier)
            if not isinstance(code,str) or not 1<=len(code)<=2048 or any(ord(c)<33 or ord(c)>126 for c in code):
                raise ValueError()
            body=urlencode({"grant_type":"authorization_code","client_id":self.client_id,"client_secret":self._secret,
                "redirect_uri":self.redirect_uri,"code":code,"code_verifier":verifier}).encode()
            raw=self._transport(self.token_endpoint,body)
            if not isinstance(raw,bytes) or len(raw)>65536:raise ValueError()
            result=json.loads(raw,object_pairs_hook=unique_pairs)
            if not isinstance(result,dict) or result.get("token_type","").lower()!="bearer":raise ValueError()
            i,a=result["id_token"],result["access_token"]
            if not all(isinstance(t,str) and 1<=len(t)<=8192 for t in (i,a)):raise ValueError()
            return i,a
        except Exception:
            raise AccessDenied("Authorization exchange failed") from None

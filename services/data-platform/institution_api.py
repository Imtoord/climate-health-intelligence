"""Framework-neutral institutional request boundary; no listener or public routes.
A future HTTP adapter must enforce TLS, body/header limits, trusted origin, no request logging,
and duplicate header rejection before constructing Request. No browser-supplied identity.
"""
import json
import re
from dataclasses import dataclass
from urllib.parse import parse_qs
from institution_access import AccessDenied, list_drafts, create_draft
from institution_sessions import login_cookie,session_cookie,clear_login_cookie,clear_session_cookie,digest
from institution_oidc import unique_pairs

ORG_PATH=re.compile(r"^/institution/organizations/([0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12})/drafts$")
@dataclass(frozen=True)
class Request:
    method: str
    path: str
    query: str=""
    cookie: str=""
    origin: str|None=None
    csrf: str|None=None
    content_type: str|None=None
    body: bytes=b""

@dataclass(frozen=True)
class Response:
    status: int
    body: bytes
    headers: tuple

def response(status,payload=None,extra=()):
    return Response(status,json.dumps(payload or {},ensure_ascii=False,allow_nan=False).encode(),(
        ("Content-Type","application/json; charset=utf-8"),("Cache-Control","no-store"),
        ("Referrer-Policy","no-referrer"),("X-Content-Type-Options","nosniff"),
        ("Content-Security-Policy","default-src 'none'; frame-ancestors 'none'"),*extra))

def cookie_value(raw,name):
    if not isinstance(raw,str) or len(raw)>8192:raise AccessDenied("Invalid cookie")
    matches=[]
    for part in raw.split(";"):
        k,sep,v=part.strip().partition("=")
        if k==name:
            if not sep:raise AccessDenied("Invalid cookie")
            matches.append(v)
    if len(matches)!=1:raise AccessDenied("Session required")
    digest(matches[0])
    return matches[0]

class InstitutionAPI:
    def __init__(self,adapter,sessions,connect,evidence_version,reader=list_drafts,writer=create_draft):
        if adapter.origin!=sessions.origin or not isinstance(evidence_version,str) or not 1<=len(evidence_version)<=50:
            raise ValueError("Invalid server configuration")
        self.adapter,self.sessions,self.connect=adapter,sessions,connect
        self.evidence_version,self.reader,self.writer=evidence_version,reader,writer

    def handle(self,r):
        try:
            if not isinstance(r,Request) or not all(isinstance(v,str) for v in (r.method,r.path,r.query,r.cookie)) or not isinstance(r.body,bytes):
                return response(400,{"error":"invalid request"})
            if len(r.path)>256 or len(r.query)>4096 or len(r.body)>4096 or len(r.cookie)>8192:
                return response(400,{"error":"invalid request"})
            if r.method not in ("GET","POST"):
                return response(405,{"error":"method not allowed"})
            if r.method=="GET" and r.body:
                return response(400,{"error":"invalid request"})
            if r.method=="POST" and r.origin!=self.adapter.origin:
                return response(403,{"error":"access denied"})
            if r.path=="/institution/login":
                if r.method!="POST":return response(405,{"error":"method not allowed"})
                if r.query or r.body:return response(400,{"error":"invalid request"})
                start=self.sessions.begin()
                return response(303,extra=(("Location",self.adapter.authorization_url(start)),("Set-Cookie",login_cookie(start.browser))))
            if r.path=="/institution/callback":
                if r.method!="GET":return response(405,{"error":"method not allowed"})
                return self._callback(r)
            if r.query:return response(400,{"error":"invalid request"})
            if r.path=="/institution/logout":
                if r.method!="POST":return response(405,{"error":"method not allowed"})
                if r.body:return response(400,{"error":"invalid request"})
                sid=cookie_value(r.cookie,"__Host-chi-session")
                self.sessions.logout(sid,origin=r.origin,csrf=r.csrf)
                return response(200,{"status":"logged-out"},(("Set-Cookie",clear_session_cookie()),))
            match=ORG_PATH.fullmatch(r.path)
            if not match:return response(404,{"error":"not found"})
            sid=cookie_value(r.cookie,"__Host-chi-session")
            identity=self.sessions.authenticate(sid,mutation=r.method=="POST",origin=r.origin,csrf=r.csrf)
            org=match.group(1)
            if r.method=="GET":
                return response(200,{"schema":"chi.institution-drafts.v1","drafts":self.reader(self.connect,identity,org)})
            if r.content_type!="application/json":return response(415,{"error":"unsupported content type"})
            data=json.loads(r.body,object_pairs_hook=unique_pairs)
            if not isinstance(data,dict) or set(data)!={"topic"} or not isinstance(data["topic"],str) or data["topic"] not in ("heat","air","planning"):
                return response(400,{"error":"invalid draft metadata"})
            draft=self.writer(self.connect,identity,org,data["topic"],self.evidence_version)
            return response(201,{"schema":"chi.institution-draft.v1","draft":draft})
        except AccessDenied:
            return response(403,{"error":"access denied"})
        except (ValueError,TypeError,UnicodeError):
            return response(400,{"error":"invalid request"})
        except Exception:
            return response(503,{"error":"temporarily unavailable"})

    def _callback(self,r):
        clear=(("Set-Cookie",clear_login_cookie()),)
        try:
            q=parse_qs(r.query,strict_parsing=True,keep_blank_values=True,max_num_fields=5,errors="strict")
            if not {"code","state","iss"}<=set(q) or not set(q)<={"code","state","iss","session_state"} or any(len(v)!=1 or not v[0] for v in q.values()) or q["iss"][0]!=self.adapter.issuer:
                raise AccessDenied("Invalid callback")
            browser=cookie_value(r.cookie,"__Host-chi-login")
            session=self.sessions.complete(browser,q["state"][0],lambda verifier:self.adapter.exchange(q["code"][0],verifier))
            # Deliberately JSON, not a browser UI. CSRF value is not an access token.
            return response(200,{"status":"authenticated","csrf":session.csrf},clear+(("Set-Cookie",session_cookie(session.session_id)),))
        except (AccessDenied,ValueError,TypeError,UnicodeError):
            return response(403,{"error":"login failed"},clear)
        except Exception:
            return response(503,{"error":"temporarily unavailable"},clear)

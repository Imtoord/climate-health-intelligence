"""Internal, bounded, single-process session foundation. No HTTP endpoint or live token exchange."""
from dataclasses import dataclass
from threading import Lock
from time import time
from secrets import token_urlsafe
from hashlib import sha256
from base64 import urlsafe_b64encode
from hmac import compare_digest
from urllib.parse import urlsplit
import re
from institution_access import AccessDenied

OPAQUE=re.compile(r"^[A-Za-z0-9_-]{43}$")
def secret(): return token_urlsafe(32)
def digest(value):
    if not isinstance(value,str) or not OPAQUE.fullmatch(value): raise AccessDenied("Invalid session context")
    return sha256(value.encode()).digest()
def challenge(verifier):
    return urlsafe_b64encode(sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")

@dataclass(frozen=True)
class LoginStart:
    browser: str
    state: str
    nonce: str
    code_challenge: str

@dataclass(frozen=True)
class PendingLogin:
    state_hash: bytes
    nonce: str
    verifier: str
    expires: float

@dataclass(frozen=True)
class SessionStart:
    session_id: str
    csrf: str
    expires: float

@dataclass
class Session:
    identity: object
    csrf_hash: bytes
    expires: float
    last_seen: float

class SessionStore:
    def __init__(self,verifier,origin,clock=time,capacity=256):
        u=urlsplit(origin)
        if u.scheme!="https" or not u.hostname or u.username or u.password or u.path or u.query or u.fragment or not 1<=capacity<=10000:
            raise ValueError("Configured HTTPS origin and bounded capacity required")
        self.verifier=verifier
        self.origin=origin
        self.clock=clock
        self.capacity=capacity
        self._lock=Lock()
        self._pending={}
        self._sessions={}

    def _prune(self,now):
        for key,p in list(self._pending.items()):
            if p.expires<=now: del self._pending[key]
        for key,s in list(self._sessions.items()):
            if s.expires<=now or s.last_seen+120<=now: del self._sessions[key]

    def begin(self):
        browser,state,nonce,verifier=(secret() for _ in range(4))
        with self._lock:
            now=self.clock();self._prune(now)
            if len(self._pending)>=self.capacity:raise AccessDenied("Login unavailable")
            self._pending[digest(browser)]=PendingLogin(digest(state),nonce,verifier,now+120)
        return LoginStart(browser,state,nonce,challenge(verifier))

    def consume(self,browser,state):
        """Consume once before the trusted exchange; wrong state also invalidates this attempt."""
        key=digest(browser)
        with self._lock:
            now=self.clock();self._prune(now)
            pending=self._pending.pop(key,None)
            if pending is None or not compare_digest(pending.state_hash,digest(state)):
                raise AccessDenied("Invalid login transaction")
            return pending

    def complete(self,browser,state,exchange):
        """exchange is a trusted server adapter accepting only the stored PKCE verifier.
        Real HTTP adapter must bind the callback code, exact redirect URI, client and issuer.
        Never expose this method directly as an HTTP token-submission endpoint.
        """
        p=self.consume(browser,state)
        id_token,access_token=exchange(p.verifier)
        identity,expires=self.verifier.verify_login(id_token,access_token,p.nonce)
        sid,csrf=secret(),secret()
        with self._lock:
            now=self.clock();self._prune(now)
            if p.expires<=now or expires<=now or len(self._sessions)>=self.capacity:
                raise AccessDenied("Session unavailable")
            deadline=min(float(expires),now+300)
            self._sessions[digest(sid)]=Session(identity,digest(csrf),deadline,now)
        return SessionStart(sid,csrf,deadline)

    def authenticate(self,sid,*,mutation=False,origin=None,csrf=None):
        key=digest(sid)
        with self._lock:
            now=self.clock();self._prune(now)
            session=self._sessions.get(key)
            if session is None:raise AccessDenied("Session required")
            if mutation and (origin!=self.origin or not compare_digest(session.csrf_hash,digest(csrf))):
                raise AccessDenied("Invalid request origin or CSRF token")
            session.last_seen=now
            return session.identity

    def logout(self,sid,*,origin,csrf):
        key=digest(sid)
        with self._lock:
            now=self.clock();self._prune(now)
            session=self._sessions.get(key)
            if session is None:raise AccessDenied("Session required")
            if origin!=self.origin or not compare_digest(session.csrf_hash,digest(csrf)):
                raise AccessDenied("Invalid request origin or CSRF token")
            del self._sessions[key]

def session_cookie(sid):
    digest(sid)
    return "__Host-chi-session="+sid+"; Path=/; Secure; HttpOnly; SameSite=Strict"

def login_cookie(browser):
    digest(browser)
    return "__Host-chi-login="+browser+"; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=120"

def clear_session_cookie():
    return "__Host-chi-session=; Path=/; Secure; HttpOnly; SameSite=Strict; Max-Age=0"

def clear_login_cookie():
    return "__Host-chi-login=; Path=/; Secure; HttpOnly; SameSite=Lax; Max-Age=0"

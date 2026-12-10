"""Internal repository only. NOT an authentication endpoint.
Identity objects are assertions from future trusted middleware; never construct from request JSON.
The connection factory must return a fresh, dedicated least-privilege service connection.
"""
from contextlib import contextmanager
from dataclasses import dataclass
from uuid import UUID, uuid4

ROLES = frozenset(("viewer","editor","reviewer","admin"))
TOPICS = frozenset(("heat","air","planning"))

class AccessDenied(Exception):
    pass

@dataclass(frozen=True)
class TrustedIdentity:
    issuer: str
    subject: str
    def __post_init__(self):
        if not all(isinstance(x,str) and 1<=len(x)<=512 and x.strip() and "\x00" not in x for x in (self.issuer,self.subject)):
            raise AccessDenied("Invalid identity context")

def organization_uuid(value):
    try:
        return UUID(str(value))
    except (ValueError,TypeError,AttributeError):
        raise AccessDenied("Invalid organization context") from None

@contextmanager
def authorized_transaction(connect,identity,organization,allowed=ROLES):
    if not isinstance(identity,TrustedIdentity):
        raise AccessDenied("Trusted identity required")
    org=organization_uuid(organization)
    with connect() as conn:
        # Enforce fresh idle connection and forbid privileged or shared public login roles.
        if conn.autocommit or conn.info.transaction_status.name!="IDLE":
            raise AccessDenied("Dedicated idle connection required")
        row=conn.execute("""SELECT r.rolsuper,r.rolbypassrls,r.rolcreaterole,r.rolcreatedb,r.rolreplication,
            session_user=current_user,
            pg_has_role(session_user,'chi_institution_runtime','MEMBER'),
            session_user IN ('chi_reader','chi_writer')
            FROM pg_catalog.pg_roles r WHERE r.rolname=session_user""").fetchone()
        if row is None or any(row[:5]) or not row[5] or not row[6] or row[7]:
            raise AccessDenied("Invalid database service role")
        conn.execute("SET LOCAL ROLE chi_institution_runtime")
        conn.execute("SET LOCAL search_path = pg_catalog, pg_temp")
        actor=conn.execute("SELECT chi_institution.resolve_identity(%s,%s)",(identity.issuer,identity.subject)).fetchone()[0]
        if actor is None:
            raise AccessDenied("Membership required")
        conn.execute("SELECT set_config('chi.actor_id',%s,true),set_config('chi.organization_id',%s,true)",(str(actor),str(org)))
        member=conn.execute("SELECT role FROM chi_institution.memberships WHERE organization_id=%s AND actor_id=%s",(org,actor)).fetchone()
        if member is None or member[0] not in allowed:
            raise AccessDenied("Membership required")
        yield conn,actor,org

def list_drafts(connect,identity,organization):
    with authorized_transaction(connect,identity,organization) as (conn,actor,org):
        rows=conn.execute("""SELECT id,topic,evidence_version,status,created_at
          FROM chi_institution.drafts WHERE organization_id=%s
          ORDER BY created_at DESC,id LIMIT 100""",(org,)).fetchall()
        return [{"id":str(i),"topic":t,"evidence_version":v,"status":s,"created_at":a.isoformat()} for i,t,v,s,a in rows]

def create_draft(connect,identity,organization,topic,evidence_version):
    # Evidence version must be chosen by trusted server configuration, not a client assertion.
    if not isinstance(topic,str) or topic not in TOPICS or not isinstance(evidence_version,str) or not 1<=len(evidence_version)<=50 or not evidence_version.strip() or "\x00" in evidence_version:
        raise ValueError("Invalid draft metadata")
    with authorized_transaction(connect,identity,organization,frozenset(("editor","admin"))) as (conn,actor,org):
        key=uuid4()
        conn.execute("""INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
            VALUES (%s,%s,%s,%s,%s)""",(org,key,actor,topic,evidence_version))
        return {"id":str(key),"topic":topic,"evidence_version":evidence_version,"status":"human-review-required"}

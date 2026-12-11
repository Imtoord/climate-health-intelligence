"""Synthetic backend integration. Run inside disposable CI container only."""
import os
from uuid import UUID
import psycopg
from institution_access import TrustedIdentity, AccessDenied, list_drafts, create_draft

A=UUID('10000000-0000-0000-0000-000000000001')
B=UUID('10000000-0000-0000-0000-000000000002')
ISSUER='https://fixture.invalid'

def connect():
    return psycopg.connect(host='127.0.0.1',dbname='postgres',user='chi_fixture_service',
        password=os.environ['CHI_FIXTURE_PASSWORD'],connect_timeout=5,
        options='-c statement_timeout=5000')

def denied(fn):
    try:
        fn()
    except AccessDenied:
        return
    raise AssertionError('Expected access denial')

editor=TrustedIdentity(ISSUER,'editor-a')
viewer=TrustedIdentity(ISSUER,'viewer-b')
admin=TrustedIdentity(ISSUER,'admin-a')
assert list_drafts(connect,editor,A)==[]
assert list_drafts(connect,viewer,B)==[]
denied(lambda: list_drafts(connect,editor,B))
denied(lambda: list_drafts(connect,TrustedIdentity('https://wrong.invalid','editor-a'),A))
denied(lambda: list_drafts(connect,{'issuer':ISSUER,'subject':'editor-a'},A))
denied(lambda: create_draft(connect,viewer,B,'heat','fixture'))
d=create_draft(connect,editor,A,'heat','fixture')
assert d['status']=='human-review-required'
assert [x['id'] for x in list_drafts(connect,admin,A)]==[d['id']]
assert list_drafts(connect,viewer,B)==[]
denied(lambda: list_drafts(connect,viewer,A))
print('Trusted backend repository integration passed.')

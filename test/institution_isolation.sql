-- Run only against a disposable database after 016_institution.sql.
-- psql -v ON_ERROR_STOP=1 -f test/institution_isolation.sql
BEGIN;
INSERT INTO chi_institution.organizations(id,label) VALUES
 ('10000000-0000-0000-0000-000000000001','Fixture A'),
 ('10000000-0000-0000-0000-000000000002','Fixture B');
INSERT INTO chi_institution.identities(id,issuer,subject) VALUES
 ('20000000-0000-0000-0000-000000000001','https://fixture.invalid','editor-a'),
 ('20000000-0000-0000-0000-000000000002','https://fixture.invalid','viewer-b'),
 ('20000000-0000-0000-0000-000000000003','https://fixture.invalid','admin-a'),
 ('20000000-0000-0000-0000-000000000004','https://fixture.invalid','reviewer-a');
INSERT INTO chi_institution.memberships VALUES
 ('10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','editor'),
 ('10000000-0000-0000-0000-000000000002','20000000-0000-0000-0000-000000000002','viewer'),
 ('10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000003','admin'),
 ('10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000004','reviewer');
-- A second tenant contains an actual record; test cross-tenant filtering against data.
INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
VALUES ('10000000-0000-0000-0000-000000000002','30000000-0000-0000-0000-000000000009','20000000-0000-0000-0000-000000000002','air','fixture');
SET LOCAL ROLE chi_institution_runtime;
DO $test$
BEGIN
 IF (SELECT count(*) FROM chi_institution.organizations)<>0 THEN RAISE EXCEPTION 'missing context exposed organizations'; END IF;
 IF (SELECT count(*) FROM chi_institution.drafts)<>0 THEN RAISE EXCEPTION 'missing context exposed drafts'; END IF;
 IF has_table_privilege(current_user,'chi_institution.identities','SELECT') OR has_table_privilege(current_user,'chi_institution.memberships','INSERT') OR has_table_privilege(current_user,'chi_institution.audit_events','INSERT') OR has_table_privilege(current_user,'chi_institution.drafts','UPDATE') OR has_table_privilege(current_user,'chi_institution.drafts','DELETE') THEN RAISE EXCEPTION 'unexpected runtime privilege'; END IF;
END;
$test$;
SELECT set_config('chi.actor_id','20000000-0000-0000-0000-000000000001',true),
 set_config('chi.organization_id','10000000-0000-0000-0000-000000000001',true);
INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
VALUES ('10000000-0000-0000-0000-000000000001','30000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','heat','fixture');
DO $test$
BEGIN
 IF (SELECT count(*) FROM chi_institution.organizations)<>1 OR (SELECT count(*) FROM chi_institution.memberships)<>1 OR (SELECT count(*) FROM chi_institution.drafts)<>1 THEN RAISE EXCEPTION 'editor scope mismatch'; END IF;
 IF (SELECT count(*) FROM chi_institution.audit_events)<>0 THEN RAISE EXCEPTION 'editor saw admin audit'; END IF;
 BEGIN
  INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
  VALUES ('10000000-0000-0000-0000-000000000002','30000000-0000-0000-0000-000000000002','20000000-0000-0000-0000-000000000001','heat','fixture');
  RAISE EXCEPTION 'cross tenant insert permitted';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
 BEGIN
  INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
  VALUES ('10000000-0000-0000-0000-000000000001','30000000-0000-0000-0000-000000000003','20000000-0000-0000-0000-000000000003','heat','fixture');
  RAISE EXCEPTION 'spoofed author permitted';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END;
$test$;
SELECT set_config('chi.organization_id','10000000-0000-0000-0000-000000000002',true);
DO $$ BEGIN IF EXISTS(SELECT 1 FROM chi_institution.organizations) OR EXISTS(SELECT 1 FROM chi_institution.drafts) THEN RAISE EXCEPTION 'nonmember context exposed rows'; END IF; END $$;
SELECT set_config('chi.actor_id','20000000-0000-0000-0000-000000000002',true);
DO $test$
BEGIN
 IF (SELECT count(*) FROM chi_institution.drafts)<>1 OR NOT EXISTS(SELECT 1 FROM chi_institution.drafts WHERE id='30000000-0000-0000-0000-000000000009') OR (SELECT count(*) FROM chi_institution.organizations)<>1 THEN RAISE EXCEPTION 'viewer isolation mismatch'; END IF;
 BEGIN
  INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
  VALUES ('10000000-0000-0000-0000-000000000002','30000000-0000-0000-0000-000000000004','20000000-0000-0000-0000-000000000002','air','fixture');
  RAISE EXCEPTION 'viewer write permitted';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END;
$test$;
SELECT set_config('chi.actor_id','20000000-0000-0000-0000-000000000004',true),
 set_config('chi.organization_id','10000000-0000-0000-0000-000000000001',true);
DO $test$
BEGIN
 IF (SELECT count(*) FROM chi_institution.drafts)<>1 THEN RAISE EXCEPTION 'reviewer read missing'; END IF;
 BEGIN
  INSERT INTO chi_institution.drafts(organization_id,id,created_by,topic,evidence_version)
  VALUES ('10000000-0000-0000-0000-000000000001','30000000-0000-0000-0000-000000000005','20000000-0000-0000-0000-000000000004','planning','fixture');
  RAISE EXCEPTION 'reviewer write permitted';
 EXCEPTION WHEN insufficient_privilege THEN NULL;
 END;
END;
$test$;
SELECT set_config('chi.actor_id','20000000-0000-0000-0000-000000000003',true);
DO $$ BEGIN IF (SELECT count(*) FROM chi_institution.audit_events WHERE event='draft-created')<>1 OR NOT EXISTS(SELECT 1 FROM chi_institution.audit_events WHERE draft_id='30000000-0000-0000-0000-000000000001') THEN RAISE EXCEPTION 'atomic audit event missing or cross-tenant audit visible'; END IF; END $$;
SELECT set_config('chi.actor_id','invalid-context',true);
DO $$ BEGIN IF EXISTS(SELECT 1 FROM chi_institution.drafts) OR EXISTS(SELECT 1 FROM chi_institution.audit_events) THEN RAISE EXCEPTION 'malformed context exposed rows'; END IF; END $$;
SELECT set_config('chi.actor_id','',true);
DO $test$ BEGIN IF EXISTS(SELECT 1 FROM chi_institution.drafts) THEN RAISE EXCEPTION 'empty context exposed rows'; END IF; END $test$;
RESET ROLE;
DELETE FROM chi_institution.memberships WHERE actor_id='20000000-0000-0000-0000-000000000001';
SET LOCAL ROLE chi_institution_runtime;
SELECT set_config('chi.actor_id','20000000-0000-0000-0000-000000000001',true);
DO $$ BEGIN IF EXISTS(SELECT 1 FROM chi_institution.drafts) THEN RAISE EXCEPTION 'revoked membership retained access'; END IF; END $$;
RESET ROLE;
ROLLBACK;

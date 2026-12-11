-- V0.16 additive institutional schema; apply manually as migration administrator.
-- Never grant chi_institution_runtime to a browser-facing or untrusted SQL client.
BEGIN;
CREATE ROLE chi_institution_runtime NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE ROLE chi_institution_audit_writer NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
CREATE SCHEMA chi_institution;
REVOKE ALL ON SCHEMA chi_institution FROM PUBLIC;
CREATE TABLE chi_institution.organizations (
 id uuid PRIMARY KEY,
 label text NOT NULL CHECK (length(btrim(label)) BETWEEN 1 AND 160)
);
CREATE TABLE chi_institution.identities (
 id uuid PRIMARY KEY,
 issuer text NOT NULL CHECK (length(issuer) BETWEEN 1 AND 512),
 subject text NOT NULL CHECK (length(subject) BETWEEN 1 AND 512),
 UNIQUE(issuer,subject)
);
CREATE TABLE chi_institution.memberships (
 organization_id uuid NOT NULL REFERENCES chi_institution.organizations(id),
 actor_id uuid NOT NULL REFERENCES chi_institution.identities(id),
 role text NOT NULL CHECK (role IN ('viewer','editor','reviewer','admin')),
 PRIMARY KEY(organization_id,actor_id)
);
CREATE TABLE chi_institution.drafts (
 organization_id uuid NOT NULL REFERENCES chi_institution.organizations(id),
 id uuid NOT NULL,
 created_by uuid NOT NULL REFERENCES chi_institution.identities(id),
 topic text NOT NULL CHECK (topic IN ('heat','air','planning')),
 evidence_version text NOT NULL CHECK(length(evidence_version) BETWEEN 1 AND 50),
 status text NOT NULL DEFAULT 'human-review-required' CHECK(status='human-review-required'),
 created_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(organization_id,id)
);
CREATE TABLE chi_institution.audit_events (
 organization_id uuid NOT NULL,
 draft_id uuid NOT NULL,
 actor_id uuid NOT NULL REFERENCES chi_institution.identities(id),
 event text NOT NULL CHECK(event='draft-created'),
 occurred_at timestamptz NOT NULL DEFAULT now(),
 PRIMARY KEY(organization_id,draft_id,event),
 FOREIGN KEY(organization_id,draft_id) REFERENCES chi_institution.drafts(organization_id,id)
);
-- These transaction-local settings are assertions by a TRUSTED backend, not authentication.
-- Missing, empty, or malformed context must match no rows.
CREATE FUNCTION chi_institution.context_uuid(setting text) RETURNS uuid
LANGUAGE sql STABLE SECURITY INVOKER SET search_path=pg_catalog AS $$
 SELECT CASE WHEN current_setting(setting,true) ~ '^[0-9a-fA-F]{8}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{4}-[0-9a-fA-F]{12}$'
 THEN current_setting(setting,true)::uuid ELSE NULL END
$$;
REVOKE ALL ON FUNCTION chi_institution.context_uuid(text) FROM PUBLIC;
GRANT EXECUTE ON FUNCTION chi_institution.context_uuid(text) TO chi_institution_runtime;
ALTER TABLE chi_institution.memberships ENABLE ROW LEVEL SECURITY;
ALTER TABLE chi_institution.memberships FORCE ROW LEVEL SECURITY;
CREATE POLICY own_membership ON chi_institution.memberships FOR SELECT TO chi_institution_runtime
 USING (actor_id=chi_institution.context_uuid('chi.actor_id') AND organization_id=chi_institution.context_uuid('chi.organization_id'));
ALTER TABLE chi_institution.organizations ENABLE ROW LEVEL SECURITY;
ALTER TABLE chi_institution.organizations FORCE ROW LEVEL SECURITY;
CREATE POLICY member_org ON chi_institution.organizations FOR SELECT TO chi_institution_runtime
 USING (EXISTS(SELECT 1 FROM chi_institution.memberships m WHERE m.organization_id=organizations.id));
ALTER TABLE chi_institution.drafts ENABLE ROW LEVEL SECURITY;
ALTER TABLE chi_institution.drafts FORCE ROW LEVEL SECURITY;
CREATE POLICY member_read ON chi_institution.drafts FOR SELECT TO chi_institution_runtime
 USING (EXISTS(SELECT 1 FROM chi_institution.memberships m WHERE m.organization_id=drafts.organization_id));
CREATE POLICY editor_create ON chi_institution.drafts FOR INSERT TO chi_institution_runtime
 WITH CHECK (created_by=chi_institution.context_uuid('chi.actor_id') AND EXISTS(
 SELECT 1 FROM chi_institution.memberships m WHERE m.organization_id=drafts.organization_id AND m.role IN ('editor','admin')));
ALTER TABLE chi_institution.audit_events ENABLE ROW LEVEL SECURITY;
ALTER TABLE chi_institution.audit_events FORCE ROW LEVEL SECURITY;
CREATE POLICY admin_audit_read ON chi_institution.audit_events FOR SELECT TO chi_institution_runtime
 USING (EXISTS(SELECT 1 FROM chi_institution.memberships m WHERE m.organization_id=audit_events.organization_id AND m.role='admin'));
-- Dedicated non-login audit writer; no read or direct runtime write privileges.
GRANT USAGE ON SCHEMA chi_institution TO chi_institution_audit_writer;
GRANT INSERT ON chi_institution.audit_events TO chi_institution_audit_writer;
CREATE POLICY audit_trigger_insert ON chi_institution.audit_events FOR INSERT TO chi_institution_audit_writer WITH CHECK (event='draft-created');
-- Trigger inserts audit event atomically with fixed search_path and no dynamic SQL.
CREATE FUNCTION chi_institution.record_draft_creation() RETURNS trigger
 LANGUAGE plpgsql SECURITY DEFINER SET search_path=pg_catalog AS $$
 BEGIN
  INSERT INTO chi_institution.audit_events(organization_id,draft_id,actor_id,event)
  VALUES(NEW.organization_id,NEW.id,NEW.created_by,'draft-created');
  RETURN NEW;
 END;
$$;
REVOKE ALL ON FUNCTION chi_institution.record_draft_creation() FROM PUBLIC;
ALTER FUNCTION chi_institution.record_draft_creation() OWNER TO chi_institution_audit_writer;
CREATE TRIGGER draft_creation_audit AFTER INSERT ON chi_institution.drafts
 FOR EACH ROW EXECUTE FUNCTION chi_institution.record_draft_creation();
GRANT USAGE ON SCHEMA chi_institution TO chi_institution_runtime;
GRANT SELECT ON chi_institution.organizations,chi_institution.memberships,chi_institution.drafts,chi_institution.audit_events TO chi_institution_runtime;
GRANT INSERT(organization_id,id,created_by,topic,evidence_version) ON chi_institution.drafts TO chi_institution_runtime;
COMMIT;

-- Apply after 016 in a disposable database. No login role or real identities provisioned.
BEGIN;
CREATE ROLE chi_identity_lookup NOLOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS;
GRANT USAGE ON SCHEMA chi_institution TO chi_identity_lookup;
GRANT SELECT(id,issuer,subject) ON chi_institution.identities TO chi_identity_lookup;
CREATE FUNCTION chi_institution.resolve_identity(p_issuer text,p_subject text) RETURNS uuid
LANGUAGE sql STABLE SECURITY DEFINER SET search_path=pg_catalog,pg_temp AS $fn$
 SELECT i.id FROM chi_institution.identities i
 WHERE length(p_issuer) BETWEEN 1 AND 512 AND length(p_subject) BETWEEN 1 AND 512
 AND i.issuer=p_issuer AND i.subject=p_subject
$fn$;
REVOKE ALL ON FUNCTION chi_institution.resolve_identity(text,text) FROM PUBLIC;
ALTER FUNCTION chi_institution.resolve_identity(text,text) OWNER TO chi_identity_lookup;
GRANT EXECUTE ON FUNCTION chi_institution.resolve_identity(text,text) TO chi_institution_runtime;
COMMIT;

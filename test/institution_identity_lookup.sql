-- Disposable database, after migrations 016 and 018.
BEGIN;
INSERT INTO chi_institution.identities(id,issuer,subject) VALUES
 ('20000000-0000-0000-0000-000000000010','https://fixture.invalid','same-subject'),
 ('20000000-0000-0000-0000-000000000011','https://other.invalid','same-subject');
SET LOCAL ROLE chi_institution_runtime;
DO $test$
BEGIN
 IF chi_institution.resolve_identity('https://fixture.invalid','same-subject') IS DISTINCT FROM '20000000-0000-0000-0000-000000000010'::uuid THEN RAISE EXCEPTION 'identity mapping mismatch'; END IF;
 IF chi_institution.resolve_identity('https://other.invalid','same-subject') IS DISTINCT FROM '20000000-0000-0000-0000-000000000011'::uuid THEN RAISE EXCEPTION 'issuer separation failed'; END IF;
 IF chi_institution.resolve_identity('https://unknown.invalid','same-subject') IS NOT NULL THEN RAISE EXCEPTION 'unknown identity accepted'; END IF;
 IF chi_institution.resolve_identity('https://fixture.invalid',repeat('x',513)) IS NOT NULL THEN RAISE EXCEPTION 'oversized subject accepted'; END IF;
 IF has_table_privilege(current_user,'chi_institution.identities','SELECT') OR has_column_privilege(current_user,'chi_institution.identities','subject','SELECT') THEN RAISE EXCEPTION 'identity enumeration privilege'; END IF;
 IF pg_has_role(current_user,'chi_identity_lookup','MEMBER') THEN RAISE EXCEPTION 'lookup owner role accessible'; END IF;
END;
$test$;
RESET ROLE;
ROLLBACK;

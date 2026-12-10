-- Synthetic only. Container teardown removes all records and role.
INSERT INTO chi_institution.organizations VALUES
 ('10000000-0000-0000-0000-000000000001','Fixture A'),
 ('10000000-0000-0000-0000-000000000002','Fixture B');
INSERT INTO chi_institution.identities VALUES
 ('20000000-0000-0000-0000-000000000001','https://fixture.invalid','editor-a'),
 ('20000000-0000-0000-0000-000000000002','https://fixture.invalid','viewer-b'),
 ('20000000-0000-0000-0000-000000000003','https://fixture.invalid','admin-a');
INSERT INTO chi_institution.memberships VALUES
 ('10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000001','editor'),
 ('10000000-0000-0000-0000-000000000002','20000000-0000-0000-0000-000000000002','viewer'),
 ('10000000-0000-0000-0000-000000000001','20000000-0000-0000-0000-000000000003','admin');
CREATE ROLE chi_fixture_service LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOREPLICATION NOBYPASSRLS PASSWORD :'fixture_password';
GRANT chi_institution_runtime TO chi_fixture_service;

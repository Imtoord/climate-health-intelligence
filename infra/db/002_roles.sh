# Sourced by the Postgres initialization entrypoint on a new database only.
psql -v ON_ERROR_STOP=1 --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" \
  -v reader_password="$CHI_READER_PASSWORD" -v writer_password="$CHI_WRITER_PASSWORD" <<'SQL'
CREATE ROLE chi_reader LOGIN PASSWORD :'reader_password';
CREATE ROLE chi_writer LOGIN PASSWORD :'writer_password';
REVOKE ALL ON SCHEMA chi FROM PUBLIC;
GRANT USAGE ON SCHEMA chi TO chi_reader, chi_writer;
GRANT SELECT ON chi.locations, chi.observations TO chi_reader;
GRANT SELECT, INSERT ON chi.locations, chi.observations TO chi_writer;
-- SELECT FOR UPDATE in store() requires UPDATE privilege on the locked table.
GRANT UPDATE (label) ON chi.locations TO chi_writer;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA chi TO chi_writer;
SQL

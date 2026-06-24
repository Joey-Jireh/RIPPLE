-- RIPPLE Database Schema
-- Run: psql -U ripple -d ripple_db -f db_schema.sql

CREATE TABLE files (
    id              SERIAL PRIMARY KEY,
    name            TEXT NOT NULL,
    original_url    TEXT NOT NULL UNIQUE,
    local_path      TEXT NOT NULL,
    sha256_hash     CHAR(64) NOT NULL,
    file_size       BIGINT NOT NULL,
    content_type    TEXT,
    dept            TEXT,
    course_code     TEXT,
    fetch_date      TIMESTAMPTZ,
    last_accessed   TIMESTAMPTZ,
    access_count    INTEGER DEFAULT 0,
    ttl_expiry      TIMESTAMPTZ,
    is_pinned       BOOLEAN DEFAULT FALSE
);

CREATE TABLE access_logs (
    id                  SERIAL PRIMARY KEY,
    file_id             INTEGER REFERENCES files(id) ON DELETE CASCADE,
    accessed_at         TIMESTAMPTZ NOT NULL,
    day_of_week         SMALLINT,  -- 0=Mon, 6=Sun
    hour_of_day         SMALLINT,  -- 0-23
    week_of_semester    SMALLINT
);

-- Index for ML queries (Teammate 1)
CREATE INDEX idx_access_logs_file_id ON access_logs(file_id);
CREATE INDEX idx_access_logs_accessed_at ON access_logs(accessed_at);

CREATE TABLE crawler_sources (
    id              SERIAL PRIMARY KEY,
    url             TEXT NOT NULL UNIQUE,
    dept            TEXT,
    last_crawled    TIMESTAMPTZ,
    status          TEXT DEFAULT 'active'
);

CREATE TABLE bandwidth_savings (
    id          SERIAL PRIMARY KEY,
    file_id     INTEGER REFERENCES files(id) ON DELETE CASCADE,
    file_size   BIGINT NOT NULL,
    served_at   TIMESTAMPTZ NOT NULL
);

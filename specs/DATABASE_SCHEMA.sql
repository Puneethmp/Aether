-- =============================================================================
-- Aether — Postgres 16 Schema (MVP)
-- =============================================================================
-- Apply with: psql $DATABASE_URL -f DATABASE_SCHEMA.sql
-- Migrations going forward managed via Alembic.
-- =============================================================================

CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";
CREATE EXTENSION IF NOT EXISTS "vector";   -- pgvector for embeddings

-- =============================================================================
-- ENUMS
-- =============================================================================

CREATE TYPE vertical_t AS ENUM (
    'satisfying_loop',
    'cute_animal',
    'miniature_world',
    'what_if',
    'comedy_reaction',
    'relaxing_ambient',
    'emotional_story'
);

CREATE TYPE asset_state_t AS ENUM (
    'idea',
    'concept_proposed',
    'concept_approved',
    'concept_rejected',
    'hook_generated',
    'script_drafted',
    'script_approved',
    'script_rejected',
    'scenes_planned',
    'generation_in_progress',
    'generation_complete',
    'edit_assembled',
    'edit_approved',
    'edit_rejected',
    'thumbnail_generated',
    'thumbnail_approved',
    'metadata_generated',
    'published',
    'failed',
    'archived'
);

CREATE TYPE platform_t AS ENUM ('youtube', 'instagram', 'tiktok');

CREATE TYPE gate_t AS ENUM ('concept', 'script', 'cut', 'thumbnail');

CREATE TYPE gate_decision_t AS ENUM ('approved', 'rejected', 'pending');

CREATE TYPE generation_kind_t AS ENUM ('image', 'video', 'voice', 'music', 'sfx', 'edit', 'subtitle', 'thumbnail');

-- =============================================================================
-- ASSETS — the central state machine record
-- =============================================================================

CREATE TABLE assets (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    slug                TEXT UNIQUE,                -- e.g., "satisfying_loop_20260513_kinetic_sand_v1"
    vertical            vertical_t NOT NULL,
    state               asset_state_t NOT NULL DEFAULT 'idea',
    title               TEXT,
    description         TEXT,
    schema_version      INTEGER NOT NULL DEFAULT 1,
    cost_inr            NUMERIC(10,2) NOT NULL DEFAULT 0,
    cost_usd            NUMERIC(10,4) NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_assets_state           ON assets(state);
CREATE INDEX idx_assets_vertical_state  ON assets(vertical, state);
CREATE INDEX idx_assets_created_at      ON assets(created_at DESC);

-- =============================================================================
-- ASSET STATE TRANSITIONS — audit log
-- =============================================================================

CREATE TABLE asset_state_transitions (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    from_state          asset_state_t,
    to_state            asset_state_t NOT NULL,
    triggered_by        TEXT NOT NULL,              -- 'system', 'operator:puneeth', 'worker:generation', etc.
    reason              TEXT,                       -- optional note (esp. on rejection)
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_transitions_asset_id   ON asset_state_transitions(asset_id);
CREATE INDEX idx_transitions_created_at ON asset_state_transitions(created_at DESC);

-- =============================================================================
-- CONCEPTS
-- =============================================================================

CREATE TABLE concepts (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    vertical            vertical_t NOT NULL,
    title               TEXT NOT NULL,
    summary             TEXT NOT NULL,
    source_trend_id     UUID,                       -- nullable; optional reference to trends
    predicted_roi       NUMERIC(8,4),
    novelty_score       NUMERIC(5,4),               -- 0..1
    embedding           VECTOR(1024),
    is_selected         BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_concepts_asset_id      ON concepts(asset_id);
CREATE INDEX idx_concepts_embedding     ON concepts USING ivfflat (embedding vector_cosine_ops);

-- =============================================================================
-- HOOKS
-- =============================================================================

CREATE TABLE hooks (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    concept_id          UUID REFERENCES concepts(id),
    visual_description  TEXT NOT NULL,
    audio_cue           TEXT,
    text_overlay        TEXT,
    score               NUMERIC(5,2),               -- Hook Engine v0 score
    score_breakdown     JSONB,                      -- {visual: 0.78, audio: 0.65, ...}
    score_confidence    TEXT,                       -- 'low' | 'medium' | 'high'
    is_selected         BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_hooks_asset_id         ON hooks(asset_id);
CREATE INDEX idx_hooks_score            ON hooks(score DESC);

-- =============================================================================
-- SCRIPTS
-- =============================================================================

CREATE TABLE scripts (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    hook_id             UUID REFERENCES hooks(id),
    version             INTEGER NOT NULL DEFAULT 1,
    body                JSONB NOT NULL,             -- structured: {hook, scenes[], closure}
    word_count          INTEGER,
    voice_word_count    INTEGER,
    qa_passed           BOOLEAN,
    qa_notes            TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_scripts_asset_id       ON scripts(asset_id);

-- =============================================================================
-- SCENES
-- =============================================================================

CREATE TABLE scenes (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    script_id           UUID NOT NULL REFERENCES scripts(id),
    sequence            INTEGER NOT NULL,
    description         TEXT NOT NULL,
    duration_ms         INTEGER NOT NULL,
    voice_line          TEXT,
    sfx                 TEXT[],
    model_assignment    TEXT NOT NULL,              -- 'veo3', 'kling2', 'runway_gen4', 'pika2', 'flux_pro_still'
    character_ids       UUID[],
    style_tokens        JSONB,
    anticipation_seed_for INTEGER,                  -- references another scene.sequence
    UNIQUE(asset_id, sequence)
);

CREATE INDEX idx_scenes_asset_id        ON scenes(asset_id);

-- =============================================================================
-- CHARACTERS — recurring character registry
-- =============================================================================

CREATE TABLE characters (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name                TEXT NOT NULL,
    vertical            vertical_t NOT NULL,
    identity_prompt     TEXT NOT NULL,              -- injected into generation prompts
    base_style_ref_url  TEXT,                       -- B2 url to canonical reference
    lora_path           TEXT,                       -- nullable; B2/git-lfs path
    voice_id            TEXT,                       -- ElevenLabs voice id
    personality_md_path TEXT,                       -- path to packages/characters/<id>/personality.md
    status              TEXT NOT NULL DEFAULT 'active',   -- 'active' | 'retired' | 'experimental'
    episode_count       INTEGER NOT NULL DEFAULT 0,
    total_views         BIGINT NOT NULL DEFAULT 0,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_characters_vertical    ON characters(vertical);
CREATE INDEX idx_characters_status      ON characters(status);

-- =============================================================================
-- VOICES — ElevenLabs voice library
-- =============================================================================

CREATE TABLE voices (
    id                  TEXT PRIMARY KEY,           -- ElevenLabs voice id
    name                TEXT NOT NULL,
    provider            TEXT NOT NULL DEFAULT 'elevenlabs',
    settings            JSONB NOT NULL,             -- {stability, similarity_boost, ...}
    sample_url          TEXT,
    usage_count         INTEGER NOT NULL DEFAULT 0,
    is_active           BOOLEAN NOT NULL DEFAULT TRUE
);

-- =============================================================================
-- GENERATIONS — every external API call producing media
-- =============================================================================

CREATE TABLE generations (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID REFERENCES assets(id) ON DELETE SET NULL,
    scene_id            UUID REFERENCES scenes(id) ON DELETE SET NULL,
    kind                generation_kind_t NOT NULL,
    provider            TEXT NOT NULL,              -- 'flux', 'veo3', 'kling2', 'elevenlabs', etc.
    model               TEXT NOT NULL,              -- specific model version
    prompt_hash         TEXT NOT NULL,              -- canonical hash for caching
    prompt              JSONB NOT NULL,             -- full prompt payload (for replay)
    seed                BIGINT,
    output_url          TEXT,                       -- B2 url
    output_mime         TEXT,
    output_duration_ms  INTEGER,
    width               INTEGER,
    height              INTEGER,
    cost_usd            NUMERIC(10,6),
    duration_ms         INTEGER,                    -- wall-clock generation time
    cache_hit           BOOLEAN NOT NULL DEFAULT FALSE,
    success             BOOLEAN NOT NULL DEFAULT FALSE,
    error               TEXT,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_generations_asset_id   ON generations(asset_id);
CREATE INDEX idx_generations_prompt_hash ON generations(prompt_hash);
CREATE INDEX idx_generations_kind_provider ON generations(kind, provider);
CREATE INDEX idx_generations_created_at ON generations(created_at DESC);

-- =============================================================================
-- GATES — operator approval audit log
-- =============================================================================

CREATE TABLE gates (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    kind                gate_t NOT NULL,
    decision            gate_decision_t NOT NULL DEFAULT 'pending',
    decided_by          TEXT,
    note                TEXT,
    selected_option_id  UUID,                       -- nullable; concept/hook/thumbnail id selected
    opened_at           TIMESTAMPTZ NOT NULL DEFAULT now(),
    decided_at          TIMESTAMPTZ,
    decision_ms         INTEGER                     -- time-to-decide in ms (instrumentation)
);

CREATE INDEX idx_gates_asset_id         ON gates(asset_id);
CREATE INDEX idx_gates_decision         ON gates(decision);
CREATE INDEX idx_gates_opened_at        ON gates(opened_at DESC);

-- =============================================================================
-- THUMBNAILS
-- =============================================================================

CREATE TABLE thumbnails (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    candidate_index     INTEGER NOT NULL,
    url                 TEXT NOT NULL,
    ctr_score           NUMERIC(5,2),
    score_breakdown     JSONB,
    is_selected         BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_thumbnails_asset_id    ON thumbnails(asset_id);

-- =============================================================================
-- METADATA
-- =============================================================================

CREATE TABLE asset_metadata (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id) ON DELETE CASCADE,
    platform            platform_t NOT NULL,
    title               TEXT NOT NULL,
    description         TEXT,
    tags                TEXT[],
    locale              TEXT NOT NULL DEFAULT 'en',
    is_kids_safe        BOOLEAN NOT NULL DEFAULT FALSE,
    contains_ai_disclosure BOOLEAN NOT NULL DEFAULT TRUE,
    UNIQUE(asset_id, platform, locale)
);

-- =============================================================================
-- PUBLISHES
-- =============================================================================

CREATE TABLE publishes (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id),
    platform            platform_t NOT NULL,
    platform_video_id   TEXT,
    platform_url        TEXT,
    scheduled_at        TIMESTAMPTZ NOT NULL,
    published_at        TIMESTAMPTZ,
    visibility          TEXT NOT NULL DEFAULT 'public',  -- 'private' | 'unlisted' | 'public'
    status              TEXT NOT NULL DEFAULT 'scheduled', -- 'scheduled' | 'published' | 'failed'
    error               TEXT,
    UNIQUE(asset_id, platform)
);

CREATE INDEX idx_publishes_scheduled_at ON publishes(scheduled_at);

-- =============================================================================
-- ANALYTICS — raw + marts
-- =============================================================================

CREATE TABLE analytics_raw (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID NOT NULL REFERENCES assets(id),
    platform            platform_t NOT NULL,
    captured_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    hours_since_publish INTEGER NOT NULL,
    views               BIGINT NOT NULL DEFAULT 0,
    watch_time_seconds  BIGINT NOT NULL DEFAULT 0,
    likes               INTEGER NOT NULL DEFAULT 0,
    comments            INTEGER NOT NULL DEFAULT 0,
    shares              INTEGER NOT NULL DEFAULT 0,
    saves               INTEGER NOT NULL DEFAULT 0,
    impressions         BIGINT,
    ctr                 NUMERIC(6,4),
    retention_curve     JSONB,                      -- platform retention curve sample
    raw_payload         JSONB
);

CREATE INDEX idx_analytics_raw_asset_platform_time ON analytics_raw(asset_id, platform, captured_at DESC);

CREATE TABLE analytics_marts_asset_day (
    asset_id            UUID NOT NULL REFERENCES assets(id),
    platform            platform_t NOT NULL,
    day                 DATE NOT NULL,
    views               BIGINT NOT NULL DEFAULT 0,
    watch_time_seconds  BIGINT NOT NULL DEFAULT 0,
    avg_pct_completed   NUMERIC(5,4),
    avg_retention_50s   NUMERIC(5,4),
    estimated_revenue_usd NUMERIC(10,4),
    PRIMARY KEY (asset_id, platform, day)
);

-- =============================================================================
-- COST EVENTS — every cost-generating action
-- =============================================================================

CREATE TABLE cost_events (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    asset_id            UUID REFERENCES assets(id) ON DELETE SET NULL,
    module              TEXT NOT NULL,              -- 'generation', 'intelligence', etc.
    provider            TEXT NOT NULL,              -- 'anthropic', 'replicate', etc.
    operation           TEXT NOT NULL,              -- 'video_gen', 'voice_gen', 'llm_completion'
    units               NUMERIC(12,4),              -- tokens, seconds, calls
    unit_type           TEXT,                       -- 'input_tokens', 'output_tokens', 'seconds'
    cost_usd            NUMERIC(10,6) NOT NULL,
    cost_inr            NUMERIC(10,4) NOT NULL,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_cost_events_asset_id   ON cost_events(asset_id);
CREATE INDEX idx_cost_events_module     ON cost_events(module);
CREATE INDEX idx_cost_events_created_at ON cost_events(created_at DESC);

-- Daily cost rollup view
CREATE VIEW cost_by_day_by_module AS
SELECT
    DATE(created_at AT TIME ZONE 'Asia/Kolkata') AS day,
    module,
    provider,
    SUM(cost_inr) AS total_inr,
    SUM(cost_usd) AS total_usd,
    COUNT(*) AS event_count
FROM cost_events
GROUP BY 1, 2, 3
ORDER BY 1 DESC, 4 DESC;

-- =============================================================================
-- PROMPTS — versioned prompt registry
-- =============================================================================

CREATE TABLE prompts (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name                TEXT NOT NULL,
    version             TEXT NOT NULL,              -- semver
    model               TEXT NOT NULL,
    temperature         NUMERIC(3,2),
    max_tokens          INTEGER,
    body_md_path        TEXT NOT NULL,              -- packages/prompts/library/...
    evaluated_at        TIMESTAMPTZ,
    eval_pass_rate      NUMERIC(5,4),
    is_active           BOOLEAN NOT NULL DEFAULT TRUE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(name, version)
);

-- =============================================================================
-- TRENDS — opportunity records
-- =============================================================================

CREATE TABLE trends (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    vertical            vertical_t NOT NULL,
    source              TEXT NOT NULL,              -- 'youtube_trending', 'reddit_aww', etc.
    source_id           TEXT,                       -- external id for dedup
    title               TEXT NOT NULL,
    url                 TEXT,
    engagement_score    NUMERIC(10,4),
    velocity_score      NUMERIC(10,4),
    embedding           VECTOR(1024),
    captured_at         TIMESTAMPTZ NOT NULL DEFAULT now(),
    UNIQUE(source, source_id)
);

CREATE INDEX idx_trends_vertical_captured ON trends(vertical, captured_at DESC);
CREATE INDEX idx_trends_embedding         ON trends USING ivfflat (embedding vector_cosine_ops);

-- =============================================================================
-- ANTI-PATTERNS — accumulating list of things to avoid
-- =============================================================================

CREATE TABLE anti_patterns (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    pattern             TEXT NOT NULL UNIQUE,
    description         TEXT NOT NULL,
    vertical            vertical_t,                 -- nullable = applies to all
    penalty_multiplier  NUMERIC(4,3) NOT NULL DEFAULT 0.90,
    evidence_asset_ids  UUID[],
    confirmed           BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

-- =============================================================================
-- FEATURE FLAGS
-- =============================================================================

CREATE TABLE feature_flags (
    key                 TEXT PRIMARY KEY,
    enabled             BOOLEAN NOT NULL DEFAULT FALSE,
    description         TEXT,
    updated_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

INSERT INTO feature_flags (key, enabled, description) VALUES
    ('hook_engine_v1',          FALSE, 'Use learned hook scoring model (false = heuristic v0)'),
    ('retention_predictor_v1',  FALSE, 'Use learned retention predictor (false = heuristic v0)'),
    ('thumbnail_ranker_v1',     FALSE, 'Use learned thumbnail CTR predictor'),
    ('auto_optimization_v1',    FALSE, 'Run automated weekly optimization (false = manual review)'),
    ('publish_to_instagram',    FALSE, 'Enable IG Reels publishing'),
    ('publish_to_tiktok',       FALSE, 'Enable TikTok publishing'),
    ('platform_youtube',        TRUE,  'YouTube Shorts publishing live');

-- =============================================================================
-- OPERATORS / AUDIT
-- =============================================================================

CREATE TABLE operators (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    email               TEXT NOT NULL UNIQUE,
    name                TEXT,
    role                TEXT NOT NULL DEFAULT 'admin',
    last_active_at      TIMESTAMPTZ
);

INSERT INTO operators (email, name, role)
VALUES ('puneethmp106@gmail.com', 'Puneeth', 'admin');

-- =============================================================================
-- DLQ — dead-letter queue surface for operator review
-- =============================================================================

CREATE TABLE dlq (
    id                  UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    queue               TEXT NOT NULL,
    payload             JSONB NOT NULL,
    error               TEXT NOT NULL,
    attempts            INTEGER NOT NULL DEFAULT 0,
    asset_id            UUID REFERENCES assets(id) ON DELETE SET NULL,
    resolved            BOOLEAN NOT NULL DEFAULT FALSE,
    created_at          TIMESTAMPTZ NOT NULL DEFAULT now()
);

CREATE INDEX idx_dlq_resolved           ON dlq(resolved, created_at DESC);

-- =============================================================================
-- TIMESTAMPS — auto-update trigger
-- =============================================================================

CREATE OR REPLACE FUNCTION set_updated_at() RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = now();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

CREATE TRIGGER assets_updated_at
    BEFORE UPDATE ON assets
    FOR EACH ROW
    EXECUTE FUNCTION set_updated_at();

-- =============================================================================
-- DONE
-- =============================================================================

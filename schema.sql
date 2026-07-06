-- =========================================================
-- BLOOM & CYCLE — Period Tracker Database Schema
-- Works as-is on SQLite; MySQL notes given inline where syntax differs.
-- =========================================================

-- ---------------------------------------------------------
-- 1. USERS
-- Stores account + cycle configuration (used to predict cycles)
-- ---------------------------------------------------------
CREATE TABLE users (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,   -- MySQL: INT AUTO_INCREMENT
    name                VARCHAR(100) NOT NULL,
    email               VARCHAR(150) NOT NULL UNIQUE,
    password_hash       VARCHAR(255) NOT NULL,               -- never store plain-text passwords
    avg_cycle_length    INTEGER DEFAULT 28,                  -- days, user-editable
    avg_period_length   INTEGER DEFAULT 5,                   -- days, used for period end estimate
    date_of_birth       DATE,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    updated_at          DATETIME DEFAULT CURRENT_TIMESTAMP
);

-- ---------------------------------------------------------
-- 2. CYCLE_LOGS
-- One row per logged period (the raw source of truth for predictions).
-- Storing every historical start date lets us compute a rolling
-- average cycle length instead of relying only on the static default.
-- ---------------------------------------------------------
CREATE TABLE cycle_logs (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL,
    period_start_date   DATE NOT NULL,
    period_end_date     DATE,                                -- nullable until period finishes
    cycle_length_days   INTEGER,                              -- computed: gap to NEXT period_start_date
    flow_intensity      VARCHAR(10) CHECK (flow_intensity IN ('Light','Medium','Heavy')),
    notes               TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- 3. DAILY_SYMPTOMS
-- One row per user per day — daily check-in / symptom diary.
-- ---------------------------------------------------------
CREATE TABLE daily_symptoms (
    id                  INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id             INTEGER NOT NULL,
    log_date            DATE NOT NULL,
    flow_intensity      VARCHAR(10) CHECK (flow_intensity IN ('None','Light','Medium','Heavy')),
    pain_level          INTEGER CHECK (pain_level BETWEEN 0 AND 10),   -- 0 = none, 10 = severe
    mood                VARCHAR(20),          -- Happy, Sensitive, Irritable, Sad, Anxious, Calm, Energetic
    symptoms            TEXT,                 -- comma-separated tags: Cramps,Bloating,Headache,Acne,Fatigue...
    notes               TEXT,
    created_at          DATETIME DEFAULT CURRENT_TIMESTAMP,
    UNIQUE (user_id, log_date),               -- one entry per user per day
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
);

-- ---------------------------------------------------------
-- Helpful indexes for fast calendar range queries
-- ---------------------------------------------------------
CREATE INDEX idx_cycle_logs_user_date   ON cycle_logs(user_id, period_start_date);
CREATE INDEX idx_symptoms_user_date     ON daily_symptoms(user_id, log_date);

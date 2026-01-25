-- PostgreSQL Database Initialization Script
-- Visa Assistant Bot
-- Run this script to manually create the database schema

-- Drop existing tables (use with caution in production!)
-- Uncomment the following lines if you want to reset the database:
-- DROP TABLE IF EXISTS notifications CASCADE;
-- DROP TABLE IF EXISTS group_participants CASCADE;
-- DROP TABLE IF EXISTS group_applications CASCADE;
-- DROP TABLE IF EXISTS visa_documents CASCADE;
-- DROP TABLE IF EXISTS visa_extensions CASCADE;
-- DROP TABLE IF EXISTS visas CASCADE;
-- DROP TABLE IF EXISTS passport_data CASCADE;
-- DROP TABLE IF EXISTS users CASCADE;

-- Users table
CREATE TABLE IF NOT EXISTS users (
    telegram_id BIGINT PRIMARY KEY,
    username VARCHAR(255),
    language VARCHAR(2) NOT NULL DEFAULT 'ru', -- 'ru' or 'en'
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_users_created_at ON users(created_at);

-- Passport data table
CREATE TABLE IF NOT EXISTS passport_data (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    full_name VARCHAR(255) NOT NULL,
    passport_number VARCHAR(50) NOT NULL,
    birth_date DATE NOT NULL,
    nationality VARCHAR(3) NOT NULL, -- ISO 3166-1 alpha-3
    gender VARCHAR(1) NOT NULL, -- 'M' or 'F'
    passport_expiry DATE NOT NULL,
    passport_photo_file_id VARCHAR(255), -- Telegram file_id
    ocr_confidence DECIMAL(5,2), -- 0.00 - 1.00
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_passport_user ON passport_data(user_id);
CREATE INDEX IF NOT EXISTS idx_passport_number ON passport_data(passport_number);

-- Visas table
CREATE TABLE IF NOT EXISTS visas (
    id SERIAL PRIMARY KEY,
    user_id BIGINT NOT NULL REFERENCES users(telegram_id) ON DELETE CASCADE,
    passport_data_id INTEGER REFERENCES passport_data(id),
    country_code VARCHAR(2) NOT NULL, -- 'ID', 'IN', 'TH', etc.
    visa_type VARCHAR(50) NOT NULL, -- 'e-visa-b211a', 'e-tourist', etc.
    status VARCHAR(20) NOT NULL, -- 'pending', 'active', 'expired', 'rejected'
    application_id VARCHAR(100), -- External visa website ID
    issue_date DATE,
    expiry_date DATE,

    -- Credentials (encrypted)
    email VARCHAR(255),
    password_encrypted TEXT,

    payment_status VARCHAR(20) NOT NULL DEFAULT 'pending', -- 'pending', 'paid', 'failed'
    payment_link TEXT,

    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_visas_user ON visas(user_id);
CREATE INDEX IF NOT EXISTS idx_visas_status ON visas(status);
CREATE INDEX IF NOT EXISTS idx_visas_expiry ON visas(expiry_date) WHERE status = 'active';

-- Visa extensions table
CREATE TABLE IF NOT EXISTS visa_extensions (
    id SERIAL PRIMARY KEY,
    visa_id INTEGER NOT NULL REFERENCES visas(id) ON DELETE CASCADE,
    extension_number INTEGER NOT NULL, -- 1, 2, 3, 4 (max for Indonesia)
    status VARCHAR(20) NOT NULL, -- 'pending', 'approved', 'rejected'
    new_expiry_date DATE,
    ticket_file_id VARCHAR(255), -- Telegram file_id for new ticket
    payment_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    payment_link TEXT,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_extension_per_visa UNIQUE(visa_id, extension_number)
);

CREATE INDEX IF NOT EXISTS idx_extensions_visa ON visa_extensions(visa_id);
CREATE INDEX IF NOT EXISTS idx_extensions_status ON visa_extensions(status);

-- Visa documents table
CREATE TABLE IF NOT EXISTS visa_documents (
    id SERIAL PRIMARY KEY,
    visa_id INTEGER NOT NULL REFERENCES visas(id) ON DELETE CASCADE,
    document_type VARCHAR(50) NOT NULL, -- 'photo', 'ticket', 'passport', 'customs'
    file_id VARCHAR(255) NOT NULL, -- Telegram file_id
    file_size INTEGER,
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_documents_visa ON visa_documents(visa_id);

-- Group applications table
CREATE TABLE IF NOT EXISTS group_applications (
    id SERIAL PRIMARY KEY,
    group_id UUID NOT NULL UNIQUE DEFAULT gen_random_uuid(),
    created_by_user_id BIGINT REFERENCES users(telegram_id),
    participant_count INTEGER NOT NULL,
    total_cost DECIMAL(10,2),
    payment_status VARCHAR(20) NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE INDEX IF NOT EXISTS idx_groups_creator ON group_applications(created_by_user_id);

-- Group participants table
CREATE TABLE IF NOT EXISTS group_participants (
    id SERIAL PRIMARY KEY,
    group_id UUID NOT NULL REFERENCES group_applications(group_id) ON DELETE CASCADE,
    passport_data_id INTEGER REFERENCES passport_data(id),
    visa_id INTEGER REFERENCES visas(id),
    participant_number INTEGER NOT NULL, -- 1, 2, 3, ... order in group

    CONSTRAINT unique_participant_in_group UNIQUE(group_id, participant_number)
);

CREATE INDEX IF NOT EXISTS idx_participants_group ON group_participants(group_id);

-- Notifications table (audit trail)
CREATE TABLE IF NOT EXISTS notifications (
    id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(telegram_id),
    visa_id INTEGER REFERENCES visas(id),
    notification_type VARCHAR(50) NOT NULL, -- 'expiry_15d', 'expiry_7d', 'expiry_3d'
    sent_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
    acknowledged BOOLEAN NOT NULL DEFAULT FALSE
);

CREATE INDEX IF NOT EXISTS idx_notifications_user ON notifications(user_id);
CREATE INDEX IF NOT EXISTS idx_notifications_sent ON notifications(sent_at);

-- Grant permissions (adjust as needed for your PostgreSQL user)
-- GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO visa_bot_user;
-- GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO visa_bot_user;

-- Success message
SELECT 'Database schema created successfully!' AS status;

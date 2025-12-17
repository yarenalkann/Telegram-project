-- Enum types
CREATE TYPE message_type AS ENUM ('text', 'photo', 'video', 'document', 'sticker', 'voice', 'audio', 'location', 'contact', 'service');
CREATE TYPE group_type AS ENUM ('public', 'private', 'channel', 'supergroup', 'group');
CREATE TYPE account_status AS ENUM ('active', 'banned', 'limited', 'inactive');

-- Accounts table (for multi-account support)
CREATE TABLE accounts (
    account_id SERIAL PRIMARY KEY,
    phone_number VARCHAR(20) NOT NULL UNIQUE,
    api_id INTEGER NOT NULL,
    api_hash VARCHAR(32) NOT NULL,
    session_string TEXT NOT NULL,
    status account_status NOT NULL DEFAULT 'active',
    last_used TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT unique_api_credentials UNIQUE (api_id, api_hash)
);

-- Groups/Channels table
CREATE TABLE groups (
    group_id BIGINT PRIMARY KEY,
    title VARCHAR(255) NOT NULL,
    username VARCHAR(32),
    type group_type NOT NULL,
    description TEXT,
    member_count INTEGER,
    is_verified BOOLEAN DEFAULT FALSE,
    is_restricted BOOLEAN DEFAULT FALSE,
    is_scam BOOLEAN DEFAULT FALSE,
    is_fake BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP WITH TIME ZONE,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    priority INTEGER DEFAULT 1 CHECK (priority BETWEEN 1 AND 5),
    category VARCHAR(50),
    is_active BOOLEAN DEFAULT TRUE
);

-- Group monitoring settings
CREATE TABLE group_monitoring (
    group_id BIGINT REFERENCES groups(group_id) ON DELETE CASCADE,
    account_id INTEGER REFERENCES accounts(account_id) ON DELETE CASCADE,
    monitor_messages BOOLEAN DEFAULT TRUE,
    monitor_users BOOLEAN DEFAULT TRUE,
    monitor_events BOOLEAN DEFAULT TRUE,
    scrape_interval INTEGER DEFAULT 300,
    last_scraped_at TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (group_id, account_id)
);

-- Users table
CREATE TABLE users (
    user_id BIGINT PRIMARY KEY,
    first_name VARCHAR(64),
    last_name VARCHAR(64),
    usernames TEXT[],
    is_bot BOOLEAN DEFAULT FALSE,
    is_verified BOOLEAN DEFAULT FALSE,
    is_restricted BOOLEAN DEFAULT FALSE,
    is_scam BOOLEAN DEFAULT FALSE,
    is_fake BOOLEAN DEFAULT FALSE,
    is_premium BOOLEAN DEFAULT FALSE,
    language_code VARCHAR(10),
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE,
    photo_id VARCHAR(255)
);

-- Group members table
CREATE TABLE group_members (
    group_id BIGINT REFERENCES groups(group_id) ON DELETE CASCADE,
    user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
    joined_at TIMESTAMP WITH TIME ZONE,
    left_at TIMESTAMP WITH TIME ZONE,
    is_admin BOOLEAN DEFAULT FALSE,
    is_creator BOOLEAN DEFAULT FALSE,
    last_updated TIMESTAMP WITH TIME ZONE,
    PRIMARY KEY (group_id, user_id)
);

-- User profile history
CREATE TABLE user_profile_history (
    history_id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
    username VARCHAR(32),
    first_name VARCHAR(64),
    last_name VARCHAR(64),
    photo_id VARCHAR(128),
    bio TEXT,
    recorded_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Messages table
CREATE TABLE messages (
    message_id BIGINT,
    group_id BIGINT REFERENCES groups(group_id) ON DELETE CASCADE,
    from_id BIGINT,
    message_type message_type NOT NULL,
    message_text TEXT,
    media_path VARCHAR(255),
    file_id VARCHAR(255),
    file_size INTEGER,
    reply_to_msg_id BIGINT,
    forward_from_id BIGINT,
    forward_from_msg_id BIGINT,
    forward_from_group_id BIGINT,
    views INTEGER,
    timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    edit_timestamp TIMESTAMP WITH TIME ZONE,
    deleted BOOLEAN DEFAULT FALSE,
    PRIMARY KEY (message_id, group_id)
);

-- Message edits history
CREATE TABLE message_edits (
    edit_id SERIAL PRIMARY KEY,
    message_id BIGINT NOT NULL,
    group_id BIGINT NOT NULL,
    edited_text TEXT NOT NULL,
    edit_timestamp TIMESTAMP WITH TIME ZONE NOT NULL,
    FOREIGN KEY (message_id, group_id) REFERENCES messages(message_id, group_id) ON DELETE CASCADE
);

-- Group events
CREATE TABLE group_events (
    event_id SERIAL PRIMARY KEY,
    group_id BIGINT REFERENCES groups(group_id) ON DELETE CASCADE,
    event_type VARCHAR(50) NOT NULL,
    user_id BIGINT,
    target_user_id BIGINT,
    old_value TEXT,
    new_value TEXT,
    message_id BIGINT,
    event_time TIMESTAMP WITH TIME ZONE NOT NULL
);

-- User activity stats
CREATE TABLE user_activity_stats (
    stat_id SERIAL PRIMARY KEY,
    user_id BIGINT REFERENCES users(user_id) ON DELETE CASCADE,
    group_id BIGINT REFERENCES groups(group_id) ON DELETE CASCADE,
    date DATE NOT NULL,
    message_count INTEGER DEFAULT 0,
    media_count INTEGER DEFAULT 0,
    reaction_count INTEGER DEFAULT 0,
    last_activity TIMESTAMP WITH TIME ZONE,
    UNIQUE (user_id, group_id, date)
);

-- Create indexes for performance

DROP INDEX IF EXISTS idx_messages_group, idx_messages_sender, idx_messages_timestamp, idx_group_members_user;


CREATE INDEX idx_messages_sender_id ON messages(sender_id);

CREATE INDEX idx_messages_group_id_timestamp ON messages(group_id, timestamp DESC);

CREATE INDEX idx_group_members_user_id ON group_members(user_id);

CREATE INDEX idx_users_usernames ON users USING GIN(usernames);

CREATE INDEX idx_messages_text_fts ON messages USING gin(to_tsvector('turkish', message_text));

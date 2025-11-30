-- Supabase table schemas
-- Run this in your Supabase SQL editor to create the tables

-- Prompts table
CREATE TABLE IF NOT EXISTS prompts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    categorization TEXT NOT NULL,
    action_item TEXT NOT NULL,
    auto_reply TEXT NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create index on timestamp for faster queries
CREATE INDEX IF NOT EXISTS idx_prompts_timestamp ON prompts(timestamp DESC);

-- Emails table
CREATE TABLE IF NOT EXISTS emails (
    id UUID PRIMARY KEY,
    sender TEXT NOT NULL,
    subject TEXT NOT NULL,
    timestamp TIMESTAMPTZ NOT NULL,
    body TEXT NOT NULL,
    category TEXT,
    action_items JSONB DEFAULT '[]'::jsonb,
    draft TEXT,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

-- Create indexes for emails table
CREATE INDEX IF NOT EXISTS idx_emails_timestamp ON emails(timestamp DESC);
CREATE INDEX IF NOT EXISTS idx_emails_category ON emails(category);
CREATE INDEX IF NOT EXISTS idx_emails_sender ON emails(sender);

-- Enable Row Level Security (optional, adjust policies as needed)
ALTER TABLE prompts ENABLE ROW LEVEL SECURITY;
ALTER TABLE emails ENABLE ROW LEVEL SECURITY;

-- Create policies that allow all operations (adjust based on your security needs)
-- For development, you might want to allow all operations
CREATE POLICY "Allow all operations on prompts" ON prompts
    FOR ALL
    USING (true)
    WITH CHECK (true);

CREATE POLICY "Allow all operations on emails" ON emails
    FOR ALL
    USING (true)
    WITH CHECK (true);

-- Drafts table
CREATE TABLE IF NOT EXISTS drafts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email_id UUID NOT NULL,
    subject TEXT NOT NULL,
    body TEXT NOT NULL,
    metadata JSONB,
    status TEXT DEFAULT 'draft',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    sent_at TIMESTAMPTZ,
    FOREIGN KEY (email_id) REFERENCES emails(id) ON DELETE CASCADE
);

-- Create indexes for drafts table
CREATE INDEX IF NOT EXISTS idx_drafts_email_id ON drafts(email_id);
CREATE INDEX IF NOT EXISTS idx_drafts_status ON drafts(status);
CREATE INDEX IF NOT EXISTS idx_drafts_created_at ON drafts(created_at DESC);

-- Enable Row Level Security for drafts
ALTER  drafts ENABLE ROW LEVEL SECURITY;

-- Create policy for drafts
CREATE POLICY "Allow all operations on drafts" ON drafts
    FOR ALL
    USING (true)
    WITH CHECK (true);

TABLE
-- Warranty Tracker Database Schema
-- Run this in your Supabase SQL editor

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    forward_email VARCHAR(255) UNIQUE, -- their unique forwarding address
    created_at TIMESTAMP DEFAULT NOW()
);

-- Warranties table
CREATE TABLE IF NOT EXISTS warranties (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    product_name VARCHAR(255) NOT NULL,
    brand VARCHAR(255),
    model_number VARCHAR(255),
    serial_number VARCHAR(255),
    purchase_date DATE,
    purchase_price DECIMAL(10,2),
    store_name VARCHAR(255),
    warranty_end_date DATE,
    warranty_months INTEGER,
    extended_warranty BOOLEAN DEFAULT FALSE,
    receipt_url TEXT,           -- S3/Supabase storage URL
    original_email TEXT,         -- Store the raw email for reference
    extracted_data JSONB,        -- All AI-extracted data
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Reminders table
CREATE TABLE IF NOT EXISTS reminders (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    warranty_id UUID REFERENCES warranties(id) ON DELETE CASCADE,
    reminder_date DATE NOT NULL,
    reminder_type VARCHAR(50),  -- 'expiring_soon', 'expired', 'claim_window'
    sent BOOLEAN DEFAULT FALSE,
    sent_at TIMESTAMP,
    created_at TIMESTAMP DEFAULT NOW()
);

-- Indexes for performance
CREATE INDEX IF NOT EXISTS idx_warranties_user_id ON warranties(user_id);
CREATE INDEX IF NOT EXISTS idx_warranties_end_date ON warranties(warranty_end_date);
CREATE INDEX IF NOT EXISTS idx_reminders_date ON reminders(reminder_date, sent);
CREATE INDEX IF NOT EXISTS idx_users_forward_email ON users(forward_email);

-- Enable Row Level Security
ALTER TABLE users ENABLE ROW LEVEL SECURITY;
ALTER TABLE warranties ENABLE ROW LEVEL SECURITY;
ALTER TABLE reminders ENABLE ROW LEVEL SECURITY;

-- RLS Policies for users table
CREATE POLICY "Users can view own data" ON users
    FOR ALL USING (auth.uid() = id);

-- RLS Policies for warranties table
CREATE POLICY "Users can view own warranties" ON warranties
    FOR SELECT USING (user_id = auth.uid());

CREATE POLICY "Users can insert own warranties" ON warranties
    FOR INSERT WITH CHECK (user_id = auth.uid());

CREATE POLICY "Users can update own warranties" ON warranties
    FOR UPDATE USING (user_id = auth.uid());

CREATE POLICY "Users can delete own warranties" ON warranties
    FOR DELETE USING (user_id = auth.uid());

-- RLS Policies for reminders table
CREATE POLICY "Users can view reminders for own warranties" ON reminders
    FOR SELECT USING (
        EXISTS (
            SELECT 1 FROM warranties
            WHERE warranties.id = reminders.warranty_id
            AND warranties.user_id = auth.uid()
        )
    );

-- Function to update updated_at timestamp
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to automatically update updated_at
CREATE TRIGGER update_warranties_updated_at
    BEFORE UPDATE ON warranties
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

-- Function to generate unique forwarding email
CREATE OR REPLACE FUNCTION generate_forward_email()
RETURNS TRIGGER AS $$
DECLARE
    unique_code VARCHAR(10);
BEGIN
    -- Generate a unique 10-character code
    unique_code := substr(md5(random()::text), 1, 10);
    NEW.forward_email := unique_code || '@track.warrantykeeper.app';
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

-- Trigger to automatically generate forwarding email on user creation
CREATE TRIGGER set_forward_email
    BEFORE INSERT ON users
    FOR EACH ROW
    WHEN (NEW.forward_email IS NULL)
    EXECUTE FUNCTION generate_forward_email();

-- Create a view for warranties with reminder status
CREATE OR REPLACE VIEW warranties_with_reminders AS
SELECT
    w.*,
    u.email as user_email,
    COUNT(DISTINCT r.id) as reminder_count,
    MAX(r.sent_at) as last_reminder_sent,
    CASE
        WHEN w.warranty_end_date < CURRENT_DATE THEN 'expired'
        WHEN w.warranty_end_date <= CURRENT_DATE + INTERVAL '7 days' THEN 'expiring_urgent'
        WHEN w.warranty_end_date <= CURRENT_DATE + INTERVAL '30 days' THEN 'expiring_soon'
        ELSE 'active'
    END as warranty_status
FROM warranties w
JOIN users u ON w.user_id = u.id
LEFT JOIN reminders r ON r.warranty_id = w.id AND r.sent = true
GROUP BY w.id, u.email;

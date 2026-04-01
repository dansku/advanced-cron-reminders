-- SQLite Reminder System Database Schema
-- Run this to initialize the reminder system database

-- Create reminders table
CREATE TABLE IF NOT EXISTS reminders (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    title TEXT NOT NULL,
    target_date DATE NOT NULL,
    priority TEXT DEFAULT 'normal',
    status TEXT DEFAULT 'active',
    advance_days INTEGER DEFAULT 0,
    type TEXT DEFAULT 'task',
    person_name TEXT,
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create notifications table
CREATE TABLE IF NOT EXISTS notifications (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    reminder_id INTEGER NOT NULL,
    notification_date DATE NOT NULL,
    delivery_status TEXT DEFAULT 'pending',
    message_text TEXT NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    sent_at TIMESTAMP,
    FOREIGN KEY (reminder_id) REFERENCES reminders (id)
);

-- Create people table (optional, for person tracking)
CREATE TABLE IF NOT EXISTS people (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT UNIQUE NOT NULL,
    notes TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create debug logs table
CREATE TABLE IF NOT EXISTS debug_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    level TEXT NOT NULL,
    component TEXT NOT NULL,
    message TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Create indexes for performance
CREATE INDEX IF NOT EXISTS idx_reminders_target_date ON reminders(target_date);
CREATE INDEX IF NOT EXISTS idx_reminders_status ON reminders(status);
CREATE INDEX IF NOT EXISTS idx_notifications_date_status ON notifications(notification_date, delivery_status);
CREATE INDEX IF NOT EXISTS idx_notifications_reminder_id ON notifications(reminder_id);

-- Create views for common queries
CREATE VIEW IF NOT EXISTS active_reminders AS
SELECT * FROM reminders WHERE status = 'active';

CREATE VIEW IF NOT EXISTS upcoming_notifications AS
SELECT n.*, r.title, r.priority, r.type, r.person_name
FROM notifications n
JOIN reminders r ON n.reminder_id = r.id
WHERE n.delivery_status = 'pending' 
AND n.notification_date <= date('now', '+7 days')
ORDER BY n.notification_date ASC, r.priority DESC;

CREATE VIEW IF NOT EXISTS failed_notifications AS
SELECT n.*, r.title, r.priority
FROM notifications n
JOIN reminders r ON n.reminder_id = r.id
WHERE n.delivery_status = 'failed';

-- Insert sample data (optional)
INSERT OR IGNORE INTO reminders (title, target_date, priority, advance_days, type, description) VALUES
('System Setup Complete', date('now', '+1 day'), 'normal', 0, 'task', 'SQLite reminder system is ready to use');

-- Set database settings for optimal performance
PRAGMA journal_mode = WAL;
PRAGMA synchronous = NORMAL;
PRAGMA temp_store = MEMORY;
PRAGMA mmap_size = 134217728; -- 128MB
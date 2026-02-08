-- Migration: 002_create_reminder_audit_tables.sql
-- Phase V - Part A: Reminders and Audit Logging
-- Creates reminders and audit_log tables for US3 and US4

-- Create reminders table for due date notifications (T011, T012)
CREATE TABLE reminders (
    id SERIAL PRIMARY KEY,
    task_id INTEGER NOT NULL REFERENCES tasks(id) ON DELETE CASCADE,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    remind_at TIMESTAMP NOT NULL,
    sent BOOLEAN DEFAULT false,
    sent_at TIMESTAMP,
    notification_method VARCHAR(20) DEFAULT 'console',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add indexes on reminders table (T014)
CREATE INDEX idx_reminders_task_id ON reminders(task_id);
CREATE INDEX idx_reminders_user_id ON reminders(user_id);
CREATE INDEX idx_reminders_remind_at ON reminders(remind_at);
CREATE INDEX idx_reminders_sent ON reminders(sent);

-- Create audit_log table for event tracking (T013)
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    event_id UUID UNIQUE NOT NULL,
    event_type VARCHAR(50) NOT NULL,
    user_id UUID NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL,
    event_data JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Add indexes on audit_log table (T014)
CREATE INDEX idx_audit_log_event_id ON audit_log(event_id);
CREATE INDEX idx_audit_log_user_id ON audit_log(user_id);
CREATE INDEX idx_audit_log_task_id ON audit_log(task_id);
CREATE INDEX idx_audit_log_event_type ON audit_log(event_type);
CREATE INDEX idx_audit_log_timestamp ON audit_log(timestamp);

-- Add comments for documentation
COMMENT ON TABLE reminders IS 'Scheduled reminders for task due dates';
COMMENT ON COLUMN reminders.remind_at IS 'When to send the reminder (typically X hours before due_date)';
COMMENT ON COLUMN reminders.sent IS 'Whether the reminder has been delivered';
COMMENT ON COLUMN reminders.notification_method IS 'Notification channel: console, email, push';

COMMENT ON TABLE audit_log IS 'Complete event history for all task operations';
COMMENT ON COLUMN audit_log.event_id IS 'Unique event identifier (UUID) for idempotency';
COMMENT ON COLUMN audit_log.event_type IS 'Event name: task.created, task.updated, task.completed, task.deleted';
COMMENT ON COLUMN audit_log.event_data IS 'Full event payload as JSON (task data, changes, metadata)';

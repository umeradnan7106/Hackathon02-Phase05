-- Migration: 001_add_advanced_features.sql
-- Phase V - Part A: Advanced Task Management
-- Adds priority, tags, due_date, recurring fields, and subtask support

-- Add priority column with validation (T004)
ALTER TABLE tasks
ADD COLUMN priority VARCHAR(10) DEFAULT 'medium'
CHECK (priority IN ('high', 'medium', 'low'));

-- Add tags column as PostgreSQL array (T005)
ALTER TABLE tasks
ADD COLUMN tags TEXT[] DEFAULT '{}';

-- Add due_date column for deadline tracking (T006)
ALTER TABLE tasks
ADD COLUMN due_date TIMESTAMP;

-- Add recurring_pattern column for recurring tasks (T007)
ALTER TABLE tasks
ADD COLUMN recurring_pattern VARCHAR(20)
CHECK (recurring_pattern IS NULL OR recurring_pattern IN ('daily', 'weekly', 'monthly'));

-- Add recurring_enabled flag (T008)
ALTER TABLE tasks
ADD COLUMN recurring_enabled BOOLEAN DEFAULT false;

-- Add parent_task_id for subtask support and recurring task chains (T009)
ALTER TABLE tasks
ADD COLUMN parent_task_id INTEGER REFERENCES tasks(id) ON DELETE SET NULL;

-- Create indexes for performance (T010)
CREATE INDEX idx_tasks_priority ON tasks(priority);
CREATE INDEX idx_tasks_tags ON tasks USING GIN(tags);
CREATE INDEX idx_tasks_due_date ON tasks(due_date);
CREATE INDEX idx_tasks_parent_task_id ON tasks(parent_task_id);

-- Add comment for documentation
COMMENT ON COLUMN tasks.priority IS 'Task priority level: high, medium, or low';
COMMENT ON COLUMN tasks.tags IS 'Array of task tags for categorization (e.g., ["work", "urgent"])';
COMMENT ON COLUMN tasks.due_date IS 'Task deadline timestamp';
COMMENT ON COLUMN tasks.recurring_pattern IS 'Recurring frequency: daily, weekly, or monthly';
COMMENT ON COLUMN tasks.recurring_enabled IS 'Whether this task should auto-recreate when completed';
COMMENT ON COLUMN tasks.parent_task_id IS 'Reference to parent task (for subtasks or recurring chains)';

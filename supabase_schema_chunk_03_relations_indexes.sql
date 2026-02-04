-- Chunk 03: Relationships and remaining tables (assignments, fairness_metric, audit_log)
-- Run this third (after chunk_01 and chunk_02)

-- Assignments table
CREATE TABLE IF NOT EXISTS assignment (
    id BIGSERIAL PRIMARY KEY,
    driver_id BIGINT NOT NULL REFERENCES driver(id) ON DELETE CASCADE,
    delivery_id BIGINT NOT NULL REFERENCES delivery(id) ON DELETE CASCADE,
    
    -- Assignment details
    status assignment_status DEFAULT 'assigned',
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    accepted_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Difficulty and fairness scoring
    difficulty_score DOUBLE PRECISION NOT NULL,
    difficulty_level difficulty_level NOT NULL,
    fairness_score DOUBLE PRECISION NOT NULL,
    
    -- Pay calculation
    base_pay DOUBLE PRECISION NOT NULL,
    difficulty_bonus DOUBLE PRECISION DEFAULT 0.0,
    traffic_bonus DOUBLE PRECISION DEFAULT 0.0,
    weather_bonus DOUBLE PRECISION DEFAULT 0.0,
    fairness_compensation DOUBLE PRECISION DEFAULT 0.0,
    final_pay DOUBLE PRECISION NOT NULL,
    
    -- Explanation and metadata
    explanation TEXT,
    reasoning_metadata JSONB,
    alternative_options JSONB,
    
    -- Actual vs estimated metrics (filled after completion)
    actual_duration INTEGER,
    actual_distance DOUBLE PRECISION,
    driver_rating DOUBLE PRECISION,
    
    -- Ensure one assignment per delivery
    CONSTRAINT unique_delivery_assignment UNIQUE (delivery_id)
);

-- Create indexes for assignments
CREATE INDEX IF NOT EXISTS idx_assignment_driver_id ON assignment (driver_id);
CREATE INDEX IF NOT EXISTS idx_assignment_delivery_id ON assignment (delivery_id);
CREATE INDEX IF NOT EXISTS idx_assignment_status ON assignment (status);
CREATE INDEX IF NOT EXISTS idx_assignment_assigned_at ON assignment (assigned_at);

-- Fairness metrics table
CREATE TABLE IF NOT EXISTS fairness_metric (
    id BIGSERIAL PRIMARY KEY,
    driver_id BIGINT NOT NULL REFERENCES driver(id) ON DELETE CASCADE,
    
    -- Time period for metrics
    period_start TIMESTAMP WITH TIME ZONE NOT NULL,
    period_end TIMESTAMP WITH TIME ZONE NOT NULL,
    
    -- Workload metrics (last 7 days)
    total_assignments INTEGER DEFAULT 0,
    total_distance DOUBLE PRECISION DEFAULT 0.0,
    total_duration INTEGER DEFAULT 0,
    total_earnings DOUBLE PRECISION DEFAULT 0.0,
    
    -- Difficulty distribution
    l1_count INTEGER DEFAULT 0,
    l2_count INTEGER DEFAULT 0,
    l3_count INTEGER DEFAULT 0,
    l4_count INTEGER DEFAULT 0,
    
    -- Fairness scores
    average_difficulty DOUBLE PRECISION DEFAULT 0.0,
    extreme_route_count INTEGER DEFAULT 0,
    fatigue_score DOUBLE PRECISION DEFAULT 0.0,
    fairness_index DOUBLE PRECISION DEFAULT 1.0,
    
    -- Additional metrics
    consecutive_difficult_days INTEGER DEFAULT 0,
    rest_periods INTEGER DEFAULT 0,
    overtime_hours DOUBLE PRECISION DEFAULT 0.0,
    
    -- Metadata for calculations
    calculation_metadata JSONB,
    
    -- Timestamps
    calculated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for fairness metrics
CREATE INDEX IF NOT EXISTS idx_fairness_driver_id ON fairness_metric (driver_id);
CREATE INDEX IF NOT EXISTS idx_fairness_period ON fairness_metric (period_start, period_end);

-- Audit logs table
CREATE TABLE IF NOT EXISTS audit_log (
    id BIGSERIAL PRIMARY KEY,
    -- Action details
    action audit_action NOT NULL,
    severity audit_severity DEFAULT 'info',
    
    -- Context
    user_id BIGINT REFERENCES "user"(id) ON DELETE SET NULL,
    driver_id BIGINT REFERENCES driver(id) ON DELETE SET NULL,
    delivery_id BIGINT REFERENCES delivery(id) ON DELETE SET NULL,
    assignment_id BIGINT REFERENCES assignment(id) ON DELETE SET NULL,
    
    -- Details
    description TEXT NOT NULL,
    inputs JSONB,
    outputs JSONB,
    reasoning TEXT,
    
    -- Bias and fairness tracking
    bias_score DOUBLE PRECISION,
    fairness_impact TEXT,
    
    -- System metadata
    system_version VARCHAR(50),
    model_version VARCHAR(50),
    ip_address VARCHAR(45),
    user_agent TEXT,
    
    -- Timestamps
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for audit logs
CREATE INDEX IF NOT EXISTS idx_audit_action ON audit_log (action);
CREATE INDEX IF NOT EXISTS idx_audit_severity ON audit_log (severity);
CREATE INDEX IF NOT EXISTS idx_audit_created_at ON audit_log (created_at);
CREATE INDEX IF NOT EXISTS idx_audit_user_id ON audit_log (user_id);

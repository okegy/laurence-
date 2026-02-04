-- OmniFair AI - Complete Supabase Database Schema
-- Run this SQL in your Supabase SQL Editor to create all tables

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create enum types
DO $$ BEGIN
    CREATE TYPE user_role AS ENUM ('admin', 'dispatcher', 'driver');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE vehicle_type AS ENUM ('bike', 'scooter', 'car', 'van');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE driver_status AS ENUM ('available', 'busy', 'offline', 'on_break');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE delivery_status AS ENUM ('pending', 'assigned', 'in_progress', 'completed', 'cancelled');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE delivery_priority AS ENUM ('low', 'normal', 'high', 'urgent');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE assignment_status AS ENUM ('assigned', 'accepted', 'in_progress', 'completed', 'cancelled');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE difficulty_level AS ENUM ('L1', 'L2', 'L3', 'L4');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE audit_action AS ENUM ('assignment_created', 'assignment_modified', 'assignment_cancelled', 'pay_calculated', 'fairness_evaluated', 'bias_detected', 'manual_override', 'system_decision');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

DO $$ BEGIN
    CREATE TYPE audit_severity AS ENUM ('info', 'warning', 'error', 'critical');
EXCEPTION
    WHEN duplicate_object THEN null;
END $$;

-- Users table
CREATE TABLE IF NOT EXISTS "user" (
    id BIGSERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    username VARCHAR(255),
    full_name VARCHAR(255),
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    role user_role DEFAULT 'driver',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index on email for faster lookups
CREATE INDEX IF NOT EXISTS idx_user_email ON "user" (email);

-- Drivers table
CREATE TABLE IF NOT EXISTS driver (
    id BIGSERIAL PRIMARY KEY,
    user_id BIGINT UNIQUE REFERENCES "user"(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    vehicle_type vehicle_type NOT NULL,
    license_plate VARCHAR(20),
    license_number VARCHAR(50),
    vehicle_capacity DOUBLE PRECISION DEFAULT 1.0,
    current_latitude DOUBLE PRECISION,
    current_longitude DOUBLE PRECISION,
    current_location_lat DOUBLE PRECISION,
    current_location_lng DOUBLE PRECISION,
    status driver_status DEFAULT 'offline',
    is_available BOOLEAN DEFAULT TRUE,
    is_verified BOOLEAN DEFAULT FALSE,
    rating DOUBLE PRECISION DEFAULT 5.0,
    average_rating DOUBLE PRECISION DEFAULT 5.0,
    total_deliveries INTEGER DEFAULT 0,
    total_distance DOUBLE PRECISION DEFAULT 0.0,
    total_earnings DOUBLE PRECISION DEFAULT 0.0,
    current_workload_score DOUBLE PRECISION DEFAULT 0.0,
    weekly_workload_score DOUBLE PRECISION DEFAULT 0.0,
    monthly_workload_score DOUBLE PRECISION DEFAULT 0.0,
    performance_features JSONB DEFAULT '{}',
    fairness_adjustments JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_driver_user_id ON driver (user_id);
CREATE INDEX IF NOT EXISTS idx_driver_status ON driver (status);
CREATE INDEX IF NOT EXISTS idx_driver_coordinates ON driver (current_latitude, current_longitude);

-- Deliveries table
CREATE TABLE IF NOT EXISTS delivery (
    id BIGSERIAL PRIMARY KEY,
    driver_id BIGINT REFERENCES driver(id) ON DELETE SET NULL,
    route_id BIGINT,
    
    -- Basic delivery info
    pickup_address VARCHAR(500) NOT NULL,
    pickup_latitude DOUBLE PRECISION NOT NULL,
    pickup_longitude DOUBLE PRECISION NOT NULL,
    pickup_lat DOUBLE PRECISION NOT NULL,
    pickup_lng DOUBLE PRECISION NOT NULL,
    delivery_address VARCHAR(500) NOT NULL,
    delivery_latitude DOUBLE PRECISION NOT NULL,
    delivery_longitude DOUBLE PRECISION NOT NULL,
    delivery_lat DOUBLE PRECISION NOT NULL,
    delivery_lng DOUBLE PRECISION NOT NULL,
    
    -- Package details
    package_weight DOUBLE PRECISION NOT NULL DEFAULT 1.0,
    package_dimensions JSONB,
    package_value DOUBLE PRECISION DEFAULT 0.0,
    special_instructions TEXT,
    
    -- Delivery constraints
    base_distance DOUBLE PRECISION,
    estimated_distance DOUBLE PRECISION NOT NULL,
    estimated_duration INTEGER NOT NULL,
    delivery_window_start TIMESTAMP WITH TIME ZONE,
    delivery_window_end TIMESTAMP WITH TIME ZONE,
    requested_pickup_time TIMESTAMP WITH TIME ZONE,
    requested_delivery_time TIMESTAMP WITH TIME ZONE,
    priority delivery_priority DEFAULT 'normal',
    
    -- Building/location details
    pickup_floor INTEGER DEFAULT 0,
    delivery_floor INTEGER DEFAULT 0,
    has_elevator_pickup BOOLEAN DEFAULT TRUE,
    has_elevator_delivery BOOLEAN DEFAULT TRUE,
    
    -- Status and timing
    status delivery_status DEFAULT 'pending',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    assigned_at TIMESTAMP WITH TIME ZONE,
    picked_up_at TIMESTAMP WITH TIME ZONE,
    delivered_at TIMESTAMP WITH TIME ZONE,
    
    -- Customer info
    customer_name VARCHAR(255) NOT NULL,
    customer_phone VARCHAR(20) NOT NULL,
    
    -- Difficulty and Fairness Metrics
    estimated_difficulty DOUBLE PRECISION DEFAULT 1.0,
    traffic_factor DOUBLE PRECISION DEFAULT 1.0,
    weather_factor DOUBLE PRECISION DEFAULT 1.0,
    final_difficulty_score DOUBLE PRECISION,
    
    -- Payment
    base_pay DOUBLE PRECISION,
    difficulty_bonus DOUBLE PRECISION DEFAULT 0.0,
    fairness_adjustment DOUBLE PRECISION DEFAULT 0.0,
    total_pay DOUBLE PRECISION,
    
    -- ML Predictions and Explanations
    ml_effort_prediction DOUBLE PRECISION,
    ml_confidence DOUBLE PRECISION,
    shap_explanation JSONB
);

-- Create indexes for deliveries
CREATE INDEX IF NOT EXISTS idx_delivery_status ON delivery (status);
CREATE INDEX IF NOT EXISTS idx_delivery_priority ON delivery (priority);
CREATE INDEX IF NOT EXISTS idx_delivery_created_at ON delivery (created_at);
CREATE INDEX IF NOT EXISTS idx_delivery_driver_id ON delivery (driver_id);
CREATE INDEX IF NOT EXISTS idx_delivery_coordinates ON delivery (pickup_latitude, pickup_longitude, delivery_latitude, delivery_longitude);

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

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for automatic updated_at
DROP TRIGGER IF EXISTS update_user_updated_at ON "user";
CREATE TRIGGER update_user_updated_at BEFORE UPDATE ON "user"
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_driver_updated_at ON driver;
CREATE TRIGGER update_driver_updated_at BEFORE UPDATE ON driver
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

DROP TRIGGER IF EXISTS update_delivery_updated_at ON delivery;
CREATE TRIGGER update_delivery_updated_at BEFORE UPDATE ON delivery
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Note: RLS (Row Level Security) policies should be configured in Supabase Dashboard
-- under Authentication > Policies for each table based on your security requirements


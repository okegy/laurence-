-- OmniFair AI - Initial Database Schema
-- This migration creates all tables with proper relationships and constraints

-- Enable necessary extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create enum types
CREATE TYPE user_role AS ENUM ('admin', 'dispatcher', 'driver');
CREATE TYPE vehicle_type AS ENUM ('bike', 'scooter', 'car', 'van');
CREATE TYPE driver_status AS ENUM ('available', 'busy', 'offline', 'on_break');
CREATE TYPE delivery_status AS ENUM ('pending', 'assigned', 'in_progress', 'delivered', 'cancelled');
CREATE TYPE delivery_priority AS ENUM ('low', 'normal', 'high', 'urgent');
CREATE TYPE assignment_status AS ENUM ('assigned', 'accepted', 'in_progress', 'completed', 'cancelled');
CREATE TYPE difficulty_level AS ENUM ('L1', 'L2', 'L3', 'L4');
CREATE TYPE audit_action AS ENUM ('assignment_created', 'assignment_modified', 'assignment_cancelled', 'pay_calculated', 'fairness_evaluated', 'bias_detected', 'manual_override', 'system_decision');
CREATE TYPE audit_severity AS ENUM ('info', 'warning', 'error', 'critical');

-- Users table
CREATE TABLE "user" (
    id SERIAL PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    hashed_password VARCHAR(255) NOT NULL,
    is_active BOOLEAN DEFAULT TRUE,
    is_superuser BOOLEAN DEFAULT FALSE,
    role user_role DEFAULT 'driver',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index on email for faster lookups
CREATE INDEX idx_user_email ON "user" (email);

-- Drivers table
CREATE TABLE driver (
    id SERIAL PRIMARY KEY,
    user_id INTEGER UNIQUE REFERENCES "user"(id) ON DELETE CASCADE,
    name VARCHAR(255) NOT NULL,
    phone VARCHAR(20) UNIQUE NOT NULL,
    vehicle_type vehicle_type NOT NULL,
    license_plate VARCHAR(20),
    current_latitude DOUBLE PRECISION,
    current_longitude DOUBLE PRECISION,
    status driver_status DEFAULT 'offline',
    is_verified BOOLEAN DEFAULT FALSE,
    rating DOUBLE PRECISION DEFAULT 5.0,
    total_deliveries INTEGER DEFAULT 0,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create indexes for better performance
CREATE INDEX idx_driver_user_id ON driver (user_id);
CREATE INDEX idx_driver_status ON driver (status);
CREATE INDEX idx_driver_coordinates ON driver (current_latitude, current_longitude);

-- Deliveries table
CREATE TABLE delivery (
    id SERIAL PRIMARY KEY,
    -- Basic delivery info
    pickup_address VARCHAR(500) NOT NULL,
    pickup_latitude DOUBLE PRECISION NOT NULL,
    pickup_longitude DOUBLE PRECISION NOT NULL,
    delivery_address VARCHAR(500) NOT NULL,
    delivery_latitude DOUBLE PRECISION NOT NULL,
    delivery_longitude DOUBLE PRECISION NOT NULL,
    
    -- Package details
    package_weight DOUBLE PRECISION NOT NULL, -- in kg
    package_dimensions JSONB,
    package_value DOUBLE PRECISION,
    special_instructions TEXT,
    
    -- Delivery constraints
    estimated_distance DOUBLE PRECISION NOT NULL, -- in km
    estimated_duration INTEGER NOT NULL, -- in minutes
    delivery_window_start TIMESTAMP WITH TIME ZONE,
    delivery_window_end TIMESTAMP WITH TIME ZONE,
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
    
    -- Customer info
    customer_name VARCHAR(255) NOT NULL,
    customer_phone VARCHAR(20) NOT NULL
);

-- Create indexes for deliveries
CREATE INDEX idx_delivery_status ON delivery (status);
CREATE INDEX idx_delivery_priority ON delivery (priority);
CREATE INDEX idx_delivery_created_at ON delivery (created_at);
CREATE INDEX idx_delivery_coordinates ON delivery (pickup_latitude, pickup_longitude, delivery_latitude, delivery_longitude);

-- Assignments table
CREATE TABLE assignment (
    id SERIAL PRIMARY KEY,
    driver_id INTEGER NOT NULL REFERENCES driver(id) ON DELETE CASCADE,
    delivery_id INTEGER NOT NULL REFERENCES delivery(id) ON DELETE CASCADE,
    
    -- Assignment details
    status assignment_status DEFAULT 'assigned',
    assigned_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    accepted_at TIMESTAMP WITH TIME ZONE,
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    
    -- Difficulty and fairness scoring
    difficulty_score DOUBLE PRECISION NOT NULL, -- 0.0 to 1.0
    difficulty_level difficulty_level NOT NULL,
    fairness_score DOUBLE PRECISION NOT NULL, -- 0.0 to 1.0
    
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
    
    -- Actual vs estimated metrics (filled after completion)
    actual_duration INTEGER, -- in minutes
    actual_distance DOUBLE PRECISION, -- in km
    driver_rating DOUBLE PRECISION, -- 1-5 stars
    
    -- Ensure one assignment per delivery
    CONSTRAINT unique_delivery_assignment UNIQUE (delivery_id)
);

-- Create indexes for assignments
CREATE INDEX idx_assignment_driver_id ON assignment (driver_id);
CREATE INDEX idx_assignment_delivery_id ON assignment (delivery_id);
CREATE INDEX idx_assignment_status ON assignment (status);
CREATE INDEX idx_assignment_assigned_at ON assignment (assigned_at);

-- Fairness metrics table
CREATE TABLE fairness_metric (
    id SERIAL PRIMARY KEY,
    driver_id INTEGER NOT NULL REFERENCES driver(id) ON DELETE CASCADE,
    
    -- Time period for metrics
    period_start TIMESTAMP WITH TIME ZONE NOT NULL,
    period_end TIMESTAMP WITH TIME ZONE NOT NULL,
    
    -- Workload metrics (last 7 days)
    total_assignments INTEGER DEFAULT 0,
    total_distance DOUBLE PRECISION DEFAULT 0.0, -- km
    total_duration INTEGER DEFAULT 0, -- minutes
    total_earnings DOUBLE PRECISION DEFAULT 0.0,
    
    -- Difficulty distribution
    l1_count INTEGER DEFAULT 0, -- Easy deliveries
    l2_count INTEGER DEFAULT 0, -- Moderate deliveries
    l3_count INTEGER DEFAULT 0, -- Hard deliveries
    l4_count INTEGER DEFAULT 0, -- Extreme deliveries
    
    -- Fairness scores
    average_difficulty DOUBLE PRECISION DEFAULT 0.0, -- 0.0 to 1.0
    extreme_route_count INTEGER DEFAULT 0, -- L3 + L4 count
    fatigue_score DOUBLE PRECISION DEFAULT 0.0, -- 0.0 to 1.0
    fairness_index DOUBLE PRECISION DEFAULT 1.0, -- 0.0 to 1.0 (1.0 = perfectly fair)
    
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
CREATE INDEX idx_fairness_driver_id ON fairness_metric (driver_id);
CREATE INDEX idx_fairness_period ON fairness_metric (period_start, period_end);

-- Audit logs table
CREATE TABLE audit_log (
    id SERIAL PRIMARY KEY,
    -- Action details
    action audit_action NOT NULL,
    severity audit_severity DEFAULT 'info',
    
    -- Context
    user_id INTEGER REFERENCES "user"(id) ON DELETE SET NULL,
    driver_id INTEGER REFERENCES driver(id) ON DELETE SET NULL,
    delivery_id INTEGER REFERENCES delivery(id) ON DELETE SET NULL,
    assignment_id INTEGER REFERENCES assignment(id) ON DELETE SET NULL,
    
    -- Details
    description TEXT NOT NULL,
    inputs JSONB,
    outputs JSONB,
    reasoning TEXT,
    
    -- Bias and fairness tracking
    bias_score DOUBLE PRECISION, -- 0.0 to 1.0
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
CREATE INDEX idx_audit_action ON audit_log (action);
CREATE INDEX idx_audit_severity ON audit_log (severity);
CREATE INDEX idx_audit_created_at ON audit_log (created_at);
CREATE INDEX idx_audit_user_id ON audit_log (user_id);

-- RLS (Row Level Security) Policies
-- Enable RLS on all tables
ALTER TABLE "user" ENABLE ROW LEVEL SECURITY;
ALTER TABLE driver ENABLE ROW LEVEL SECURITY;
ALTER TABLE delivery ENABLE ROW LEVEL SECURITY;
ALTER TABLE assignment ENABLE ROW LEVEL SECURITY;
ALTER TABLE fairness_metric ENABLE ROW LEVEL SECURITY;
ALTER TABLE audit_log ENABLE ROW LEVEL SECURITY;

-- Create policies for users table
CREATE POLICY "Users can view their own profile" ON "user"
    FOR SELECT USING (auth.uid()::text = id::text OR role IN ('admin', 'dispatcher'));

CREATE POLICY "Admins can manage all users" ON "user"
    FOR ALL USING (EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role = 'admin'));

-- Create policies for drivers table
CREATE POLICY "Drivers can view their own profile" ON driver
    FOR SELECT USING (user_id = auth.uid()::integer OR EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

CREATE POLICY "Drivers can update their own location and status" ON driver
    FOR UPDATE USING (user_id = auth.uid()::integer OR EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

CREATE POLICY "Admins and dispatchers can manage drivers" ON driver
    FOR ALL USING (EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

-- Create policies for deliveries table
CREATE POLICY "Authenticated users can view deliveries" ON delivery
    FOR SELECT USING (auth.role() IS NOT NULL);

CREATE POLICY "Admins and dispatchers can manage deliveries" ON delivery
    FOR ALL USING (EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

-- Create policies for assignments table
CREATE POLICY "Drivers can view their assignments" ON assignment
    FOR SELECT USING (driver_id IN (SELECT id FROM driver WHERE user_id = auth.uid()::integer) OR EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

CREATE POLICY "Drivers can update their assignments" ON assignment
    FOR UPDATE USING (driver_id IN (SELECT id FROM driver WHERE user_id = auth.uid()::integer) OR EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

CREATE POLICY "Admins and dispatchers can manage assignments" ON assignment
    FOR ALL USING (EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

-- Create policies for fairness metrics table
CREATE POLICY "Drivers can view their fairness metrics" ON fairness_metric
    FOR SELECT USING (driver_id IN (SELECT id FROM driver WHERE user_id = auth.uid()::integer) OR EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role IN ('admin', 'dispatcher')));

CREATE POLICY "System can insert fairness metrics" ON fairness_metric
    FOR INSERT WITH CHECK (TRUE);

-- Create policies for audit logs table
CREATE POLICY "Authenticated users can insert audit logs" ON audit_log
    FOR INSERT WITH CHECK (auth.role() IS NOT NULL);

CREATE POLICY "Admins can view all audit logs" ON audit_log
    FOR SELECT USING (EXISTS (SELECT 1 FROM "user" u WHERE u.id = auth.uid()::integer AND u.role = 'admin'));

-- Create updated_at trigger function
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = NOW();
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Create triggers for automatic updated_at
CREATE TRIGGER update_user_updated_at BEFORE UPDATE ON "user"
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_driver_updated_at BEFORE UPDATE ON driver
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Insert default users with secure passwords
INSERT INTO "user" (email, hashed_password, is_active, is_superuser, role) VALUES
('admin@omnifair.ai', '$2b$12$LQv3c1yqBWVHxkd0LHAkCOYz6TtxMQJqhN8/LewdBPj/RK.PZvO.S', TRUE, TRUE, 'admin'),
('dispatcher@omnifair.ai', '$2b$12$4uG69iDIzK5B4bM1q5qWGeO7QrJ5hP8vN2mK9sL3tY7uI8oJ9pQ0S', TRUE, FALSE, 'dispatcher'),
('driver@omnifair.ai', '$2b$12$x7Y8z9A0b1C2d3E4f5G6h7I8j9K0l1M2n3O4p5Q6r7S8t9U0v1W2x3Y', TRUE, FALSE, 'driver');

-- Insert sample drivers
INSERT INTO driver (user_id, name, phone, vehicle_type, license_plate, status, is_verified, rating) VALUES
((SELECT id FROM "user" WHERE email = 'driver@omnifair.ai'), 'John Smith', '+1234567890', 'car', 'ABC123', 'available', TRUE, 4.8);

-- Insert sample deliveries
INSERT INTO delivery (
    pickup_address, pickup_latitude, pickup_longitude,
    delivery_address, delivery_latitude, delivery_longitude,
    package_weight, package_value, estimated_distance, estimated_duration,
    customer_name, customer_phone, status, priority
) VALUES
('123 Main St, Downtown', 40.7128, -74.0060, '456 Oak Ave, Uptown', 40.7589, -73.9851, 5.5, 150.0, 8.2, 25, 'Alice Johnson', '+1987654321', 'pending', 'normal'),
('789 Pine Rd, Midtown', 40.7505, -73.9934, '321 Elm St, Suburb', 40.7282, -74.0776, 12.0, 300.0, 15.7, 45, 'Bob Wilson', '+1876543210', 'pending', 'high'),
('555 Broadway, Theater District', 40.7590, -73.9845, '777 Market St, Financial', 40.7074, -74.0113, 2.3, 75.0, 6.1, 18, 'Carol Davis', '+1765432109', 'pending', 'urgent');

COMMIT;
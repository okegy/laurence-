-- Chunk 02: Core tables (users, driver, delivery)
-- Run this second (after chunk_01)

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

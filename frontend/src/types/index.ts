// Type definitions for OmniFair AI

export interface User {
  id: number
  email: string
  username: string
  full_name?: string
  role: 'admin' | 'dispatcher' | 'driver'
  is_active: boolean
}

export interface Driver {
  id: number
  user_id: number
  license_number: string
  vehicle_type: 'bike' | 'car' | 'truck'
  vehicle_capacity: number
  total_deliveries: number
  total_distance: number
  total_earnings: number
  average_rating: number
  current_workload_score: number
  weekly_workload_score: number
  monthly_workload_score: number
  is_available: boolean
  current_location_lat?: number
  current_location_lng?: number
  created_at: string
  updated_at?: string
}

export interface Delivery {
  id: number
  driver_id?: number
  route_id?: number
  pickup_address: string
  pickup_lat: number
  pickup_lng: number
  delivery_address: string
  delivery_lat: number
  delivery_lng: number
  customer_name?: string
  customer_phone?: string
  package_weight?: number
  package_value?: number
  special_instructions?: string
  requested_pickup_time?: string
  requested_delivery_time?: string
  estimated_duration?: number
  status: 'pending' | 'assigned' | 'in_progress' | 'completed' | 'cancelled'
  priority: 'low' | 'normal' | 'high' | 'urgent'
  base_distance?: number
  estimated_difficulty?: number
  traffic_factor?: number
  weather_factor?: number
  final_difficulty_score?: number
  base_pay?: number
  difficulty_bonus?: number
  fairness_adjustment?: number
  total_pay?: number
  ml_effort_prediction?: number
  ml_confidence?: number
  shap_explanation?: any
  created_at: string
  assigned_at?: string
  picked_up_at?: string
  delivered_at?: string
}

export interface Route {
  id: number
  driver_id: number
  name?: string
  status: 'planned' | 'active' | 'completed' | 'cancelled'
  total_distance?: number
  estimated_duration?: number
  total_deliveries: number
  average_difficulty?: number
  workload_score?: number
  fairness_score?: number
  optimization_algorithm?: string
  total_base_pay?: number
  total_bonuses?: number
  total_pay?: number
  assignment_explanation?: string
  fairness_justification?: string
  created_at: string
  started_at?: string
  completed_at?: string
}

export interface FairnessMetrics {
  driver_id: number
  driver_name: string
  workload_score: number
  difficulty_average: number
  pay_per_hour: number
  recent_assignments: number
  fairness_adjustment: number
  explanation: string
  performance_summary: {
    total_deliveries: number
    total_distance: number
    total_earnings: number
    average_rating: number
  }
}

export interface AssignmentResult {
  delivery_id: number
  driver_id: number
  fairness_score: number
  pay_amount: number
  explanation: string
  alternative_options: Array<{
    driver_id: number
    score: number
    reason: string
  }>
}

export interface DashboardMetrics {
  delivery_metrics: {
    total: number
    pending: number
    active: number
    completed_today: number
  }
  driver_metrics: {
    total: number
    available: number
    utilization_rate: number
  }
  financial_metrics: {
    revenue_today: number
    revenue_week: number
    avg_delivery_value: number
  }
  fairness_metrics: {
    avg_difficulty: number
    fairness_score: number
  }
  ml_model: {
    status: string
    version: string
    last_training?: string
    should_retrain: boolean
  }
}

export interface DeliveryExplanation {
  delivery_id: number
  difficulty_analysis: {
    base_difficulty: number
    factors: {
      distance: string
      traffic: string
      weather: string
      priority: string
      package_weight: string
    }
  }
  pay_breakdown: {
    base_pay: number
    difficulty_bonus: number
    fairness_adjustment: number
    total_pay: number
  }
  ml_prediction: {
    effort_prediction: number
    confidence: number
    explanation: any
  }
  driver_fairness?: {
    workload_score: number
    difficulty_average: number
    recent_assignments: number
    explanation: string
  }
}
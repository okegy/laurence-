import { type ClassValue, clsx } from "clsx"
import { twMerge } from "tailwind-merge"
 
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs))
}

/**
 * Format currency value
 */
export function formatCurrency(value: number | undefined | null): string {
  if (value === undefined || value === null) return '$0.00'
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  }).format(value)
}

/**
 * Format distance in miles
 */
export function formatDistance(miles: number | undefined | null): string {
  if (miles === undefined || miles === null) return '0 mi'
  if (miles < 0.1) return `${(miles * 5280).toFixed(0)} ft`
  return `${miles.toFixed(1)} mi`
}

/**
 * Format datetime string
 */
export function formatDateTime(dateString: string | undefined | null): string {
  if (!dateString) return 'N/A'
  try {
    const date = new Date(dateString)
    return new Intl.DateTimeFormat('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
      hour: 'numeric',
      minute: '2-digit',
    }).format(date)
  } catch {
    return dateString
  }
}

/**
 * Get difficulty color class based on score
 * Score range: 0.3 - 3.0
 * L1 (Easy): 0.3-0.75 (green)
 * L2 (Moderate): 0.75-1.25 (yellow)
 * L3 (Hard): 1.25-2.0 (orange)
 * L4 (Extreme): 2.0-3.0 (red)
 */
export function getDifficultyColor(score: number | undefined | null): string {
  if (score === undefined || score === null) return 'bg-gray-100 text-gray-800'
  
  if (score < 0.75) {
    return 'bg-green-100 text-green-800'
  } else if (score < 1.25) {
    return 'bg-yellow-100 text-yellow-800'
  } else if (score < 2.0) {
    return 'bg-orange-100 text-orange-800'
  } else {
    return 'bg-red-100 text-red-800'
  }
}

/**
 * Get fairness color class based on score
 * Score range: 0.0 - 1.0
 * Higher is better (more fair)
 */
export function getFairnessColor(score: number | undefined | null): string {
  if (score === undefined || score === null) return 'bg-gray-100 text-gray-800'
  
  if (score >= 0.8) {
    return 'bg-green-100 text-green-800'
  } else if (score >= 0.6) {
    return 'bg-yellow-100 text-yellow-800'
  } else if (score >= 0.4) {
    return 'bg-orange-100 text-orange-800'
  } else {
    return 'bg-red-100 text-red-800'
  }
}

/**
 * Format time duration in minutes
 */
export function formatDuration(minutes: number | undefined | null): string {
  if (minutes === undefined || minutes === null) return '0 min'
  if (minutes < 60) return `${Math.round(minutes)} min`
  const hours = Math.floor(minutes / 60)
  const mins = Math.round(minutes % 60)
  return mins > 0 ? `${hours}h ${mins}m` : `${hours}h`
}

/**
 * Calculate distance between two coordinates (Haversine formula)
 */
export function calculateDistance(
  lat1: number,
  lng1: number,
  lat2: number,
  lng2: number
): number {
  const R = 3959 // Earth radius in miles
  const dLat = (lat2 - lat1) * Math.PI / 180
  const dLng = (lng2 - lng1) * Math.PI / 180
  const a =
    Math.sin(dLat / 2) * Math.sin(dLat / 2) +
    Math.cos(lat1 * Math.PI / 180) *
      Math.cos(lat2 * Math.PI / 180) *
      Math.sin(dLng / 2) *
      Math.sin(dLng / 2)
  const c = 2 * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a))
  return R * c
}

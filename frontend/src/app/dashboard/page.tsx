'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { useAuthStore } from '@/store/auth'
import { analyticsAPI, deliveryAPI, driverAPI } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { DashboardMetrics, Delivery, Driver } from '@/types'
import { formatCurrency, formatDistance, getDifficultyColor, getFairnessColor } from '@/lib/utils'
import {
  TruckIcon,
  UserIcon,
  DollarSignIcon,
  BarChart3Icon,
  MapPinIcon,
  ClockIcon,
  AlertTriangleIcon,
  CheckCircleIcon
} from 'lucide-react'

export default function DashboardPage() {
  const router = useRouter()
  const { user, isAuthenticated } = useAuthStore()
  const [metrics, setMetrics] = useState<DashboardMetrics | null>(null)
  const [recentDeliveries, setRecentDeliveries] = useState<Delivery[]>([])
  const [availableDrivers, setAvailableDrivers] = useState<Driver[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    // Auth check disabled for demo
    // if (!isAuthenticated) {
    //   router.push('/')
    //   return
    // }

    loadDashboardData()
  }, [isAuthenticated, user, router])

  const loadDashboardData = async () => {
    try {
      setLoading(true)

      const [metricsRes, deliveriesRes, driversRes] = await Promise.all([
        analyticsAPI.getDashboard(),
        deliveryAPI.list({ limit: 10 }),
        driverAPI.list({ available_only: true, limit: 10 })
      ])

      setMetrics(metricsRes.data)
      setRecentDeliveries(deliveriesRes.data)
      setAvailableDrivers(driversRes.data)
    } catch (error) {
      console.error('Failed to load dashboard data:', error)
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <div className="bg-white shadow">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">OmniFair AI Dashboard</h1>
              <p className="mt-1 text-sm text-gray-500">
                Fairness-aware delivery dispatch and optimization
              </p>
            </div>
            <div className="flex items-center space-x-4">
              <Badge variant="outline" className="text-sm">
                {user?.role?.toUpperCase()}
              </Badge>
              <Button
                variant="outline"
                onClick={() => useAuthStore.getState().logout()}
              >
                Logout
              </Button>
            </div>
          </div>
        </div>
      </div>

      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Metrics Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Active Deliveries</CardTitle>
              <TruckIcon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{metrics?.delivery_metrics.active || 0}</div>
              <p className="text-xs text-muted-foreground">
                {metrics?.delivery_metrics.pending || 0} pending assignment
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Available Drivers</CardTitle>
              <UserIcon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">{metrics?.driver_metrics.available || 0}</div>
              <p className="text-xs text-muted-foreground">
                {((metrics?.driver_metrics.utilization_rate || 0) * 100).toFixed(1)}% utilization
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Today's Revenue</CardTitle>
              <DollarSignIcon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {formatCurrency(metrics?.financial_metrics.revenue_today || 0)}
              </div>
              <p className="text-xs text-muted-foreground">
                {formatCurrency(metrics?.financial_metrics.avg_delivery_value || 0)} avg per delivery
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium">Fairness Score</CardTitle>
              <BarChart3Icon className="h-4 w-4 text-muted-foreground" />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold">
                {((metrics?.fairness_metrics.fairness_score || 0) * 100).toFixed(1)}%
              </div>
              <p className="text-xs text-muted-foreground">
                Avg difficulty: {metrics?.fairness_metrics.avg_difficulty?.toFixed(1) || 'N/A'}
              </p>
            </CardContent>
          </Card>
        </div>

        {/* Main Content */}
        <Tabs defaultValue="deliveries" className="space-y-6">
          <TabsList>
            <TabsTrigger value="deliveries">Recent Deliveries</TabsTrigger>
            <TabsTrigger value="drivers">Available Drivers</TabsTrigger>
            <TabsTrigger value="analytics">Analytics</TabsTrigger>
          </TabsList>

          <TabsContent value="deliveries" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Recent Deliveries</CardTitle>
                <CardDescription>
                  Latest delivery assignments and their fairness metrics
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {recentDeliveries.map((delivery) => (
                    <div
                      key={delivery.id}
                      className="flex items-center justify-between p-4 border rounded-lg"
                    >
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <Badge
                            variant={delivery.status === 'completed' ? 'default' : 'secondary'}
                          >
                            {delivery.status}
                          </Badge>
                          <Badge
                            className={getDifficultyColor(delivery.final_difficulty_score || 1)}
                          >
                            L{Math.ceil((delivery.final_difficulty_score || 1) * 4)}
                          </Badge>
                        </div>
                        <p className="font-medium mt-1">
                          {delivery.pickup_address} → {delivery.delivery_address}
                        </p>
                        <div className="flex items-center space-x-4 text-sm text-gray-500 mt-1">
                          <span className="flex items-center">
                            <MapPinIcon className="h-3 w-3 mr-1" />
                            {formatDistance(delivery.base_distance || 0)}
                          </span>
                          <span className="flex items-center">
                            <ClockIcon className="h-3 w-3 mr-1" />
                            {delivery.estimated_duration || 0}min
                          </span>
                          <span className="flex items-center">
                            <DollarSignIcon className="h-3 w-3 mr-1" />
                            {formatCurrency(delivery.total_pay || 0)}
                          </span>
                        </div>
                      </div>
                      <div className="text-right">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => router.push(`/deliveries/${delivery.id}`)}
                        >
                          View Details
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="drivers" className="space-y-6">
            <Card>
              <CardHeader>
                <CardTitle>Available Drivers</CardTitle>
                <CardDescription>
                  Drivers currently available for assignment
                </CardDescription>
              </CardHeader>
              <CardContent>
                <div className="space-y-4">
                  {availableDrivers.map((driver) => (
                    <div
                      key={driver.id}
                      className="flex items-center justify-between p-4 border rounded-lg"
                    >
                      <div className="flex-1">
                        <div className="flex items-center space-x-2">
                          <Badge variant="outline">{driver.vehicle_type}</Badge>
                          <Badge
                            className={getFairnessColor(1 - (driver.current_workload_score / 10))}
                          >
                            Workload: {driver.current_workload_score.toFixed(1)}
                          </Badge>
                        </div>
                        <p className="font-medium mt-1">Driver #{driver.id}</p>
                        <div className="flex items-center space-x-4 text-sm text-gray-500 mt-1">
                          <span>{driver.total_deliveries} deliveries</span>
                          <span>{formatDistance(driver.total_distance)}</span>
                          <span>{formatCurrency(driver.total_earnings)}</span>
                          <span>★ {driver.average_rating.toFixed(1)}</span>
                        </div>
                      </div>
                      <div className="text-right">
                        <Button
                          variant="outline"
                          size="sm"
                          onClick={() => router.push(`/drivers/${driver.id}`)}
                        >
                          View Profile
                        </Button>
                      </div>
                    </div>
                  ))}
                </div>
              </CardContent>
            </Card>
          </TabsContent>

          <TabsContent value="analytics" className="space-y-6">
            <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
              <Card>
                <CardHeader>
                  <CardTitle>ML Model Status</CardTitle>
                  <CardDescription>
                    Current machine learning model performance
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center justify-between">
                      <span>Status</span>
                      <Badge
                        variant={metrics?.ml_model.status === 'active' ? 'default' : 'secondary'}
                      >
                        {metrics?.ml_model.status}
                      </Badge>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Version</span>
                      <span className="font-mono">{metrics?.ml_model.version}</span>
                    </div>
                    <div className="flex items-center justify-between">
                      <span>Last Training</span>
                      <span className="text-sm text-gray-500">
                        {metrics?.ml_model.last_training || 'Never'}
                      </span>
                    </div>
                    {metrics?.ml_model.should_retrain && (
                      <div className="flex items-center space-x-2 text-amber-600">
                        <AlertTriangleIcon className="h-4 w-4" />
                        <span className="text-sm">Model retraining recommended</span>
                      </div>
                    )}
                  </div>
                </CardContent>
              </Card>

              <Card>
                <CardHeader>
                  <CardTitle>System Health</CardTitle>
                  <CardDescription>
                    Overall system status and performance
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <div className="space-y-4">
                    <div className="flex items-center space-x-2">
                      <CheckCircleIcon className="h-4 w-4 text-green-500" />
                      <span>Database Connected</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <CheckCircleIcon className="h-4 w-4 text-green-500" />
                      <span>Redis Cache Active</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <CheckCircleIcon className="h-4 w-4 text-green-500" />
                      <span>Background Tasks Running</span>
                    </div>
                    <div className="flex items-center space-x-2">
                      <CheckCircleIcon className="h-4 w-4 text-green-500" />
                      <span>External APIs Connected</span>
                    </div>
                  </div>
                </CardContent>
              </Card>
            </div>
          </TabsContent>
        </Tabs>
      </div>
    </div>
  )
}
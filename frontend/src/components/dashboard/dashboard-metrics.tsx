'use client'

import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card'
import { TrendingUp, TrendingDown, Users, Package, DollarSign, Activity } from 'lucide-react'

interface DashboardMetricsProps {
  data: any
}

export function DashboardMetrics({ data }: DashboardMetricsProps) {
  if (!data) {
    return (
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
        {[...Array(4)].map((_, i) => (
          <Card key={i} className="animate-pulse">
            <CardHeader className="pb-2">
              <div className="h-4 bg-gray-200 rounded w-3/4"></div>
            </CardHeader>
            <CardContent>
              <div className="h-8 bg-gray-200 rounded w-1/2 mb-2"></div>
              <div className="h-3 bg-gray-200 rounded w-full"></div>
            </CardContent>
          </Card>
        ))}
      </div>
    )
  }

  const metrics = [
    {
      title: 'Active Deliveries',
      value: data.delivery_metrics?.active || 0,
      change: '+12%',
      trend: 'up',
      icon: Package,
      color: 'text-blue-600'
    },
    {
      title: 'Available Drivers',
      value: data.driver_metrics?.available || 0,
      change: `${Math.round((data.driver_metrics?.utilization_rate || 0) * 100)}% utilized`,
      trend: 'neutral',
      icon: Users,
      color: 'text-green-600'
    },
    {
      title: "Today's Revenue",
      value: `$${data.financial_metrics?.revenue_today?.toFixed(2) || '0.00'}`,
      change: '+8.2%',
      trend: 'up',
      icon: DollarSign,
      color: 'text-emerald-600'
    },
    {
      title: 'Fairness Score',
      value: data.fairness_metrics?.fairness_score?.toFixed(2) || '0.00',
      change: 'Excellent',
      trend: 'up',
      icon: Activity,
      color: 'text-purple-600'
    }
  ]

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6">
      {metrics.map((metric, index) => {
        const Icon = metric.icon
        return (
          <Card key={index}>
            <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
              <CardTitle className="text-sm font-medium text-gray-600">
                {metric.title}
              </CardTitle>
              <Icon className={`h-4 w-4 ${metric.color}`} />
            </CardHeader>
            <CardContent>
              <div className="text-2xl font-bold text-gray-900">{metric.value}</div>
              <div className="flex items-center text-xs text-gray-500 mt-1">
                {metric.trend === 'up' && <TrendingUp className="h-3 w-3 text-green-500 mr-1" />}
                {metric.trend === 'down' && <TrendingDown className="h-3 w-3 text-red-500 mr-1" />}
                <span>{metric.change}</span>
              </div>
            </CardContent>
          </Card>
        )
      })}
    </div>
  )
}
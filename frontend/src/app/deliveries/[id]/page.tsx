'use client'

import { useEffect, useState } from 'react'
import { useRouter } from 'next/navigation'
import { deliveryAPI, driverAPI } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { Delivery, DeliveryExplanation, Driver } from '@/types'
import { formatCurrency, formatDistance, formatDateTime, getDifficultyColor } from '@/lib/utils'
import { 
  ArrowLeftIcon, 
  MapPinIcon, 
  PackageIcon, 
  DollarSignIcon,
  ClockIcon,
  UserIcon,
  BarChart3Icon,
  InfoIcon,
  TruckIcon
} from 'lucide-react'

interface DeliveryDetailPageProps {
  params: { id: string }
}

export default function DeliveryDetailPage({ params }: DeliveryDetailPageProps) {
  const router = useRouter()
  const [delivery, setDelivery] = useState<Delivery | null>(null)
  const [explanation, setExplanation] = useState<DeliveryExplanation | null>(null)
  const [assignedDriver, setAssignedDriver] = useState<Driver | null>(null)
  const [availableDrivers, setAvailableDrivers] = useState<Driver[]>([])
  const [loading, setLoading] = useState(true)
  const [assigning, setAssigning] = useState(false)

  useEffect(() => {
    loadDeliveryData()
  }, [params.id])

  const loadDeliveryData = async () => {
    try {
      setLoading(true)
      
      const deliveryRes = await deliveryAPI.get(parseInt(params.id))
      const delivery = deliveryRes.data
      setDelivery(delivery)

      // Load explanation if delivery is assigned
      if (delivery.driver_id) {
        const explanationRes = await deliveryAPI.getExplanation(delivery.id)
        setExplanation(explanationRes.data)

        const driverRes = await driverAPI.get(delivery.driver_id)
        setAssignedDriver(driverRes.data)
      }

      // Load available drivers for manual assignment
      if (delivery.status === 'pending') {
        const driversRes = await driverAPI.list({ available_only: true })
        setAvailableDrivers(driversRes.data)
      }
    } catch (error) {
      console.error('Failed to load delivery data:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleAssignDelivery = async (driverIds?: number[]) => {
    if (!delivery) return

    try {
      setAssigning(true)
      
      await deliveryAPI.assign(delivery.id, { driver_ids: driverIds })
      
      // Reload data to show assignment
      await loadDeliveryData()
    } catch (error) {
      console.error('Failed to assign delivery:', error)
    } finally {
      setAssigning(false)
    }
  }

  const handleStatusUpdate = async (status: string) => {
    if (!delivery) return

    try {
      await deliveryAPI.updateStatus(delivery.id, status)
      await loadDeliveryData()
    } catch (error) {
      console.error('Failed to update status:', error)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="animate-spin rounded-full h-32 w-32 border-b-2 border-primary"></div>
      </div>
    )
  }

  if (!delivery) {
    return (
      <div className="min-h-screen flex items-center justify-center">
        <div className="text-center">
          <h2 className="text-2xl font-bold text-gray-900">Delivery Not Found</h2>
          <p className="text-gray-500 mt-2">The delivery you're looking for doesn't exist.</p>
          <Button onClick={() => router.back()} className="mt-4">
            Go Back
          </Button>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <Button
            variant="ghost"
            onClick={() => router.back()}
            className="mb-4"
          >
            <ArrowLeftIcon className="h-4 w-4 mr-2" />
            Back to Dashboard
          </Button>
          
          <div className="flex items-center justify-between">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">
                Delivery #{delivery.id}
              </h1>
              <p className="mt-1 text-sm text-gray-500">
                Created {formatDateTime(delivery.created_at)}
              </p>
            </div>
            
            <div className="flex items-center space-x-2">
              <Badge
                variant={delivery.status === 'completed' ? 'default' : 'secondary'}
              >
                {delivery.status.toUpperCase()}
              </Badge>
              <Badge className={getDifficultyColor(delivery.final_difficulty_score || 1)}>
                Difficulty: L{Math.ceil((delivery.final_difficulty_score || 1) * 4)}
              </Badge>
            </div>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-8">
          {/* Main Content */}
          <div className="lg:col-span-2 space-y-6">
            {/* Delivery Details */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <MapPinIcon className="h-5 w-5 mr-2" />
                  Route Details
                </CardTitle>
              </CardHeader>
              <CardContent className="space-y-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <h4 className="font-medium text-gray-900">Pickup</h4>
                    <p className="text-sm text-gray-600">{delivery.pickup_address}</p>
                    <p className="text-xs text-gray-500">
                      {delivery.pickup_lat.toFixed(4)}, {delivery.pickup_lng.toFixed(4)}
                    </p>
                  </div>
                  <div>
                    <h4 className="font-medium text-gray-900">Delivery</h4>
                    <p className="text-sm text-gray-600">{delivery.delivery_address}</p>
                    <p className="text-xs text-gray-500">
                      {delivery.delivery_lat.toFixed(4)}, {delivery.delivery_lng.toFixed(4)}
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-3 gap-4 pt-4 border-t">
                  <div className="text-center">
                    <p className="text-sm text-gray-500">Distance</p>
                    <p className="font-medium">{formatDistance(delivery.base_distance || 0)}</p>
                  </div>
                  <div className="text-center">
                    <p className="text-sm text-gray-500">Duration</p>
                    <p className="font-medium">{delivery.estimated_duration || 0} min</p>
                  </div>
                  <div className="text-center">
                    <p className="text-sm text-gray-500">Priority</p>
                    <Badge variant="outline">{delivery.priority.toUpperCase()}</Badge>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Package Information */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <PackageIcon className="h-5 w-5 mr-2" />
                  Package Information
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="grid grid-cols-2 gap-4">
                  <div>
                    <p className="text-sm text-gray-500">Customer</p>
                    <p className="font-medium">{delivery.customer_name || 'N/A'}</p>
                    <p className="text-sm text-gray-600">{delivery.customer_phone || 'N/A'}</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-500">Package Details</p>
                    <p className="font-medium">{delivery.package_weight} lbs</p>
                    <p className="text-sm text-gray-600">
                      Value: {formatCurrency(delivery.package_value || 0)}
                    </p>
                  </div>
                </div>
                
                {delivery.special_instructions && (
                  <div className="mt-4 pt-4 border-t">
                    <p className="text-sm text-gray-500">Special Instructions</p>
                    <p className="text-sm text-gray-900">{delivery.special_instructions}</p>
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Explainability */}
            {explanation && (
              <Card>
                <CardHeader>
                  <CardTitle className="flex items-center">
                    <InfoIcon className="h-5 w-5 mr-2" />
                    Assignment Explanation
                  </CardTitle>
                  <CardDescription>
                    Why this delivery was assigned this way
                  </CardDescription>
                </CardHeader>
                <CardContent>
                  <Tabs defaultValue="difficulty" className="w-full">
                    <TabsList className="grid w-full grid-cols-3">
                      <TabsTrigger value="difficulty">Difficulty Analysis</TabsTrigger>
                      <TabsTrigger value="pay">Pay Breakdown</TabsTrigger>
                      <TabsTrigger value="ml">ML Insights</TabsTrigger>
                    </TabsList>
                    
                    <TabsContent value="difficulty" className="space-y-4">
                      <div>
                        <h4 className="font-medium mb-2">Difficulty Factors</h4>
                        <div className="space-y-2">
                          {Object.entries(explanation.difficulty_analysis.factors).map(([key, value]) => (
                            <div key={key} className="flex justify-between text-sm">
                              <span className="capitalize">{key.replace('_', ' ')}</span>
                              <span className="font-medium">{value}</span>
                            </div>
                          ))}
                        </div>
                        <div className="mt-4 p-3 bg-blue-50 rounded-lg">
                          <p className="text-sm">
                            <strong>Final Difficulty Score:</strong> {explanation.difficulty_analysis.base_difficulty.toFixed(2)}
                          </p>
                        </div>
                      </div>
                    </TabsContent>
                    
                    <TabsContent value="pay" className="space-y-4">
                      <div>
                        <h4 className="font-medium mb-2">Pay Calculation</h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>Base Pay</span>
                            <span>{formatCurrency(explanation.pay_breakdown.base_pay)}</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Difficulty Bonus</span>
                            <span>{formatCurrency(explanation.pay_breakdown.difficulty_bonus)}</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Fairness Adjustment</span>
                            <span>{formatCurrency(explanation.pay_breakdown.fairness_adjustment)}</span>
                          </div>
                          <div className="flex justify-between font-medium border-t pt-2">
                            <span>Total Pay</span>
                            <span>{formatCurrency(explanation.pay_breakdown.total_pay)}</span>
                          </div>
                        </div>
                      </div>
                    </TabsContent>
                    
                    <TabsContent value="ml" className="space-y-4">
                      <div>
                        <h4 className="font-medium mb-2">ML Prediction</h4>
                        <div className="space-y-2">
                          <div className="flex justify-between text-sm">
                            <span>Effort Prediction</span>
                            <span>{explanation.ml_prediction.effort_prediction.toFixed(2)}x</span>
                          </div>
                          <div className="flex justify-between text-sm">
                            <span>Confidence</span>
                            <span>{(explanation.ml_prediction.confidence * 100).toFixed(1)}%</span>
                          </div>
                        </div>
                        {explanation.ml_prediction.explanation && (
                          <div className="mt-4 p-3 bg-green-50 rounded-lg">
                            <p className="text-sm">{explanation.ml_prediction.explanation.explanation}</p>
                          </div>
                        )}
                      </div>
                    </TabsContent>
                  </Tabs>
                </CardContent>
              </Card>
            )}
          </div>

          {/* Sidebar */}
          <div className="space-y-6">
            {/* Assignment Status */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <TruckIcon className="h-5 w-5 mr-2" />
                  Assignment
                </CardTitle>
              </CardHeader>
              <CardContent>
                {assignedDriver ? (
                  <div className="space-y-4">
                    <div>
                      <p className="text-sm text-gray-500">Assigned Driver</p>
                      <p className="font-medium">Driver #{assignedDriver.id}</p>
                      <p className="text-sm text-gray-600">{assignedDriver.vehicle_type}</p>
                    </div>
                    
                    <div className="grid grid-cols-2 gap-2 text-sm">
                      <div>
                        <p className="text-gray-500">Rating</p>
                        <p className="font-medium">★ {assignedDriver.average_rating.toFixed(1)}</p>
                      </div>
                      <div>
                        <p className="text-gray-500">Workload</p>
                        <p className="font-medium">{assignedDriver.current_workload_score.toFixed(1)}</p>
                      </div>
                    </div>

                    {delivery.status === 'assigned' && (
                      <div className="space-y-2">
                        <Button
                          size="sm"
                          className="w-full"
                          onClick={() => handleStatusUpdate('in_progress')}
                        >
                          Mark In Progress
                        </Button>
                      </div>
                    )}

                    {delivery.status === 'in_progress' && (
                      <Button
                        size="sm"
                        className="w-full"
                        onClick={() => handleStatusUpdate('completed')}
                      >
                        Mark Completed
                      </Button>
                    )}
                  </div>
                ) : (
                  <div className="space-y-4">
                    <p className="text-sm text-gray-500">No driver assigned</p>
                    
                    {delivery.status === 'pending' && (
                      <div className="space-y-2">
                        <Button
                          size="sm"
                          className="w-full"
                          onClick={() => handleAssignDelivery()}
                          disabled={assigning}
                        >
                          {assigning ? 'Assigning...' : 'Auto-Assign (Fair)'}
                        </Button>
                        
                        {availableDrivers.length > 0 && (
                          <div className="text-xs text-gray-500">
                            {availableDrivers.length} drivers available
                          </div>
                        )}
                      </div>
                    )}
                  </div>
                )}
              </CardContent>
            </Card>

            {/* Pay Information */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <DollarSignIcon className="h-5 w-5 mr-2" />
                  Payment
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-2">
                  <div className="flex justify-between text-sm">
                    <span>Base Pay</span>
                    <span>{formatCurrency(delivery.base_pay || 0)}</span>
                  </div>
                  {delivery.difficulty_bonus && (
                    <div className="flex justify-between text-sm">
                      <span>Difficulty Bonus</span>
                      <span>{formatCurrency(delivery.difficulty_bonus)}</span>
                    </div>
                  )}
                  {delivery.fairness_adjustment && (
                    <div className="flex justify-between text-sm">
                      <span>Fairness Adjustment</span>
                      <span>{formatCurrency(delivery.fairness_adjustment)}</span>
                    </div>
                  )}
                  <div className="flex justify-between font-medium border-t pt-2">
                    <span>Total Pay</span>
                    <span>{formatCurrency(delivery.total_pay || 0)}</span>
                  </div>
                </div>
              </CardContent>
            </Card>

            {/* Timeline */}
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center">
                  <ClockIcon className="h-5 w-5 mr-2" />
                  Timeline
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-3">
                  <div className="flex items-center space-x-2">
                    <div className="w-2 h-2 bg-blue-500 rounded-full"></div>
                    <div>
                      <p className="text-sm font-medium">Created</p>
                      <p className="text-xs text-gray-500">
                        {formatDateTime(delivery.created_at)}
                      </p>
                    </div>
                  </div>
                  
                  {delivery.assigned_at && (
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-yellow-500 rounded-full"></div>
                      <div>
                        <p className="text-sm font-medium">Assigned</p>
                        <p className="text-xs text-gray-500">
                          {formatDateTime(delivery.assigned_at)}
                        </p>
                      </div>
                    </div>
                  )}
                  
                  {delivery.picked_up_at && (
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-orange-500 rounded-full"></div>
                      <div>
                        <p className="text-sm font-medium">Picked Up</p>
                        <p className="text-xs text-gray-500">
                          {formatDateTime(delivery.picked_up_at)}
                        </p>
                      </div>
                    </div>
                  )}
                  
                  {delivery.delivered_at && (
                    <div className="flex items-center space-x-2">
                      <div className="w-2 h-2 bg-green-500 rounded-full"></div>
                      <div>
                        <p className="text-sm font-medium">Delivered</p>
                        <p className="text-xs text-gray-500">
                          {formatDateTime(delivery.delivered_at)}
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              </CardContent>
            </Card>
          </div>
        </div>
      </div>
    </div>
  )
}
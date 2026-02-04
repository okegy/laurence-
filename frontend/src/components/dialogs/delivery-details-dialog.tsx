'use client'

import { useState, useEffect } from 'react'
import { deliveryAPI, driverAPI } from '@/lib/api'
import { Delivery, DeliveryExplanation, Driver } from '@/types'
import {
  Dialog,
  DialogContent,
  DialogDescription,
  DialogHeader,
  DialogTitle,
} from '@/components/ui/dialog'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs'
import { formatCurrency, formatDistance, formatDateTime, getDifficultyColor } from '@/lib/utils'
import { 
  MapPinIcon, 
  PackageIcon, 
  DollarSignIcon,
  ClockIcon,
  UserIcon,
  InfoIcon,
  TruckIcon
} from 'lucide-react'

interface DeliveryDetailsDialogProps {
  delivery: Delivery | null
  open: boolean
  onOpenChange: (open: boolean) => void
  onUpdate?: () => void
}

export function DeliveryDetailsDialog({
  delivery,
  open,
  onOpenChange,
  onUpdate,
}: DeliveryDetailsDialogProps) {
  const [explanation, setExplanation] = useState<DeliveryExplanation | null>(null)
  const [assignedDriver, setAssignedDriver] = useState<Driver | null>(null)
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    if (delivery && open) {
      loadDetails()
    }
  }, [delivery, open])

  const loadDetails = async () => {
    if (!delivery) return

    try {
      setLoading(true)

      // Load explanation if delivery is assigned
      if (delivery.driver_id) {
        try {
          const explanationRes = await deliveryAPI.getExplanation(delivery.id)
          setExplanation(explanationRes.data)
        } catch (e) {
          console.error('Failed to load explanation:', e)
        }

        try {
          const driverRes = await driverAPI.get(delivery.driver_id)
          setAssignedDriver(driverRes.data)
        } catch (e) {
          console.error('Failed to load driver:', e)
        }
      }
    } catch (error) {
      console.error('Failed to load delivery details:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleStatusUpdate = async (status: string) => {
    if (!delivery) return

    try {
      await deliveryAPI.updateStatus(delivery.id, status)
      onUpdate?.()
      onOpenChange(false)
    } catch (error) {
      console.error('Failed to update status:', error)
    }
  }

  if (!delivery) return null

  return (
    <Dialog open={open} onOpenChange={onOpenChange}>
      <DialogContent className="max-w-4xl max-h-[90vh] overflow-y-auto">
        <DialogHeader>
          <DialogTitle className="flex items-center justify-between">
            <span>Delivery #{delivery.id}</span>
            <div className="flex items-center space-x-2">
              <Badge
                variant={delivery.status === 'completed' ? 'default' : 'secondary'}
              >
                {delivery.status.toUpperCase()}
              </Badge>
              {delivery.final_difficulty_score && (
                <Badge className={getDifficultyColor(delivery.final_difficulty_score)}>
                  L{Math.ceil(delivery.final_difficulty_score * 4)}
                </Badge>
              )}
            </div>
          </DialogTitle>
          <DialogDescription>
            Created {formatDateTime(delivery.created_at)}
          </DialogDescription>
        </DialogHeader>

        <div className="space-y-6">
          {/* Route Details */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center text-lg">
                <MapPinIcon className="h-4 w-4 mr-2" />
                Route Details
              </CardTitle>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div>
                  <h4 className="font-medium text-sm text-gray-500 mb-1">Pickup</h4>
                  <p className="text-sm">{delivery.pickup_address}</p>
                </div>
                <div>
                  <h4 className="font-medium text-sm text-gray-500 mb-1">Delivery</h4>
                  <p className="text-sm">{delivery.delivery_address}</p>
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4 pt-4 border-t">
                <div className="text-center">
                  <p className="text-xs text-gray-500">Distance</p>
                  <p className="font-medium">{formatDistance(delivery.base_distance || 0)}</p>
                </div>
                <div className="text-center">
                  <p className="text-xs text-gray-500">Duration</p>
                  <p className="font-medium">{delivery.estimated_duration || 0} min</p>
                </div>
                <div className="text-center">
                  <p className="text-xs text-gray-500">Priority</p>
                  <Badge variant="outline" className="mt-1">{delivery.priority}</Badge>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Package Information */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center text-lg">
                <PackageIcon className="h-4 w-4 mr-2" />
                Package Information
              </CardTitle>
            </CardHeader>
            <CardContent>
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <p className="text-xs text-gray-500">Customer</p>
                  <p className="font-medium">{delivery.customer_name || 'N/A'}</p>
                  <p className="text-sm text-gray-600">{delivery.customer_phone || 'N/A'}</p>
                </div>
                <div>
                  <p className="text-xs text-gray-500">Package</p>
                  <p className="font-medium">{delivery.package_weight} lbs</p>
                  <p className="text-sm text-gray-600">
                    Value: {formatCurrency(delivery.package_value || 0)}
                  </p>
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Assignment & Payment */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center text-lg">
                  <TruckIcon className="h-4 w-4 mr-2" />
                  Assignment
                </CardTitle>
              </CardHeader>
              <CardContent>
                {assignedDriver ? (
                  <div className="space-y-2">
                    <p className="text-sm">
                      <span className="text-gray-500">Driver:</span>{' '}
                      <span className="font-medium">#{assignedDriver.id}</span>
                    </p>
                    <p className="text-sm text-gray-600">{assignedDriver.vehicle_type}</p>
                    {delivery.status === 'assigned' && (
                      <Button
                        size="sm"
                        className="w-full mt-2"
                        onClick={() => handleStatusUpdate('in_progress')}
                      >
                        Mark In Progress
                      </Button>
                    )}
                    {delivery.status === 'in_progress' && (
                      <Button
                        size="sm"
                        className="w-full mt-2"
                        onClick={() => handleStatusUpdate('completed')}
                      >
                        Mark Completed
                      </Button>
                    )}
                  </div>
                ) : (
                  <p className="text-sm text-gray-500">No driver assigned</p>
                )}
              </CardContent>
            </Card>

            <Card>
              <CardHeader>
                <CardTitle className="flex items-center text-lg">
                  <DollarSignIcon className="h-4 w-4 mr-2" />
                  Payment
                </CardTitle>
              </CardHeader>
              <CardContent>
                <div className="space-y-1">
                  <div className="flex justify-between text-sm">
                    <span className="text-gray-500">Base Pay</span>
                    <span>{formatCurrency(delivery.base_pay || 0)}</span>
                  </div>
                  {delivery.difficulty_bonus && (
                    <div className="flex justify-between text-sm">
                      <span className="text-gray-500">Difficulty Bonus</span>
                      <span>{formatCurrency(delivery.difficulty_bonus)}</span>
                    </div>
                  )}
                  <div className="flex justify-between font-medium border-t pt-1">
                    <span>Total Pay</span>
                    <span>{formatCurrency(delivery.total_pay || 0)}</span>
                  </div>
                </div>
              </CardContent>
            </Card>
          </div>

          {/* Explanation */}
          {explanation && (
            <Card>
              <CardHeader>
                <CardTitle className="flex items-center text-lg">
                  <InfoIcon className="h-4 w-4 mr-2" />
                  Assignment Explanation
                </CardTitle>
                <CardDescription>
                  Why this delivery was assigned this way
                </CardDescription>
              </CardHeader>
              <CardContent>
                <Tabs defaultValue="difficulty" className="w-full">
                  <TabsList className="grid w-full grid-cols-3">
                    <TabsTrigger value="difficulty">Difficulty</TabsTrigger>
                    <TabsTrigger value="pay">Pay</TabsTrigger>
                    <TabsTrigger value="ml">ML Insights</TabsTrigger>
                  </TabsList>
                  
                  <TabsContent value="difficulty" className="space-y-2">
                    <div className="text-sm space-y-1">
                      {Object.entries(explanation.difficulty_analysis.factors).map(([key, value]) => (
                        <div key={key} className="flex justify-between">
                          <span className="capitalize text-gray-600">{key.replace('_', ' ')}</span>
                          <span className="font-medium">{value}</span>
                        </div>
                      ))}
                    </div>
                  </TabsContent>
                  
                  <TabsContent value="pay" className="space-y-2">
                    <div className="text-sm space-y-1">
                      <div className="flex justify-between">
                        <span className="text-gray-600">Base Pay</span>
                        <span>{formatCurrency(explanation.pay_breakdown.base_pay)}</span>
                      </div>
                      <div className="flex justify-between">
                        <span className="text-gray-600">Total Pay</span>
                        <span className="font-medium">
                          {formatCurrency(explanation.pay_breakdown.total_pay)}
                        </span>
                      </div>
                    </div>
                  </TabsContent>
                  
                  <TabsContent value="ml" className="space-y-2">
                    <div className="text-sm">
                      <div className="flex justify-between mb-2">
                        <span className="text-gray-600">Effort Prediction</span>
                        <span>{explanation.ml_prediction.effort_prediction.toFixed(2)}x</span>
                      </div>
                      {explanation.ml_prediction.explanation && (
                        <p className="text-xs text-gray-600 mt-2">
                          {explanation.ml_prediction.explanation.explanation || 
                           JSON.stringify(explanation.ml_prediction.explanation)}
                        </p>
                      )}
                    </div>
                  </TabsContent>
                </Tabs>
              </CardContent>
            </Card>
          )}
        </div>
      </DialogContent>
    </Dialog>
  )
}


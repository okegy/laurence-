'use client'

import { useEffect, useState } from 'react'
import { deliveryAPI } from '@/lib/api'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Badge } from '@/components/ui/badge'
import { Plus, MapPin, Clock, DollarSign, User, Package } from 'lucide-react'
import { CreateDeliveryDialog } from '@/components/dialogs/create-delivery-dialog'
import { DeliveryDetailsDialog } from '@/components/dialogs/delivery-details-dialog'
import { formatCurrency, formatDateTime, getDifficultyColor } from '@/lib/utils'

export function DeliveryList() {
  const [deliveries, setDeliveries] = useState([])
  const [loading, setLoading] = useState(true)
  const [showCreateDialog, setShowCreateDialog] = useState(false)
  const [selectedDelivery, setSelectedDelivery] = useState(null)

  useEffect(() => {
    fetchDeliveries()
  }, [])

  const fetchDeliveries = async () => {
    try {
      const response = await deliveryAPI.list({ limit: 50 })
      setDeliveries(response.data)
    } catch (error) {
      console.error('Failed to fetch deliveries:', error)
    } finally {
      setLoading(false)
    }
  }

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'pending': return 'bg-yellow-100 text-yellow-800'
      case 'assigned': return 'bg-blue-100 text-blue-800'
      case 'in_progress': return 'bg-purple-100 text-purple-800'
      case 'completed': return 'bg-green-100 text-green-800'
      case 'cancelled': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  const getPriorityColor = (priority: string) => {
    switch (priority) {
      case 'low': return 'bg-gray-100 text-gray-800'
      case 'normal': return 'bg-blue-100 text-blue-800'
      case 'high': return 'bg-orange-100 text-orange-800'
      case 'urgent': return 'bg-red-100 text-red-800'
      default: return 'bg-gray-100 text-gray-800'
    }
  }

  if (loading) {
    return (
      <Card>
        <CardHeader>
          <CardTitle>Deliveries</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {[...Array(5)].map((_, i) => (
              <div key={i} className="animate-pulse">
                <div className="h-20 bg-gray-200 rounded"></div>
              </div>
            ))}
          </div>
        </CardContent>
      </Card>
    )
  }

  return (
    <>
      <Card>
        <CardHeader>
          <div className="flex justify-between items-center">
            <div>
              <CardTitle>Deliveries</CardTitle>
              <CardDescription>
                Manage and track all delivery requests
              </CardDescription>
            </div>
            <Button onClick={() => setShowCreateDialog(true)}>
              <Plus className="h-4 w-4 mr-2" />
              New Delivery
            </Button>
          </div>
        </CardHeader>
        <CardContent>
          <div className="space-y-4">
            {deliveries.map((delivery: any) => (
              <div
                key={delivery.id}
                className="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer transition-colors"
                onClick={() => setSelectedDelivery(delivery)}
              >
                <div className="flex justify-between items-start mb-3">
                  <div className="flex items-center space-x-2">
                    <Badge className={getStatusColor(delivery.status)}>
                      {delivery.status.replace('_', ' ')}
                    </Badge>
                    <Badge className={getPriorityColor(delivery.priority)}>
                      {delivery.priority}
                    </Badge>
                    {delivery.final_difficulty_score && (
                      <Badge className={getDifficultyColor(delivery.final_difficulty_score)}>
                        Difficulty: {delivery.final_difficulty_score.toFixed(1)}
                      </Badge>
                    )}
                  </div>
                  <div className="text-right">
                    <p className="text-sm font-medium">#{delivery.id}</p>
                    <p className="text-xs text-gray-500">
                      {formatDateTime(delivery.created_at)}
                    </p>
                  </div>
                </div>

                <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                  <div className="flex items-start space-x-2">
                    <MapPin className="h-4 w-4 text-gray-400 mt-0.5" />
                    <div className="text-sm">
                      <p className="font-medium">From:</p>
                      <p className="text-gray-600">{delivery.pickup_address}</p>
                      <p className="font-medium mt-1">To:</p>
                      <p className="text-gray-600">{delivery.delivery_address}</p>
                    </div>
                  </div>

                  <div className="flex items-start space-x-2">
                    <User className="h-4 w-4 text-gray-400 mt-0.5" />
                    <div className="text-sm">
                      <p className="font-medium">Customer:</p>
                      <p className="text-gray-600">{delivery.customer_name || 'N/A'}</p>
                      {delivery.package_weight && (
                        <>
                          <p className="font-medium mt-1">Weight:</p>
                          <p className="text-gray-600">{delivery.package_weight} lbs</p>
                        </>
                      )}
                    </div>
                  </div>

                  <div className="flex items-start space-x-2">
                    <DollarSign className="h-4 w-4 text-gray-400 mt-0.5" />
                    <div className="text-sm">
                      <p className="font-medium">Pay:</p>
                      <p className="text-gray-600">
                        {delivery.total_pay ? formatCurrency(delivery.total_pay) : 'Calculating...'}
                      </p>
                      {delivery.estimated_duration && (
                        <>
                          <p className="font-medium mt-1">Duration:</p>
                          <p className="text-gray-600">{delivery.estimated_duration} min</p>
                        </>
                      )}
                    </div>
                  </div>
                </div>

                {delivery.driver_id && (
                  <div className="mt-3 pt-3 border-t">
                    <p className="text-sm text-gray-600">
                      <span className="font-medium">Assigned to Driver:</span> #{delivery.driver_id}
                    </p>
                  </div>
                )}
              </div>
            ))}

            {deliveries.length === 0 && (
              <div className="text-center py-8">
                <Package className="h-12 w-12 text-gray-400 mx-auto mb-4" />
                <p className="text-gray-500">No deliveries found</p>
                <Button 
                  onClick={() => setShowCreateDialog(true)}
                  className="mt-4"
                >
                  Create First Delivery
                </Button>
              </div>
            )}
          </div>
        </CardContent>
      </Card>

      <CreateDeliveryDialog
        open={showCreateDialog}
        onOpenChange={setShowCreateDialog}
        onSuccess={() => {
          fetchDeliveries()
          setShowCreateDialog(false)
        }}
      />

      <DeliveryDetailsDialog
        delivery={selectedDelivery}
        open={!!selectedDelivery}
        onOpenChange={(open) => !open && setSelectedDelivery(null)}
        onUpdate={fetchDeliveries}
      />
    </>
  )
}
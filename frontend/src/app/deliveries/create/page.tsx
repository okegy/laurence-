'use client'

import { useState } from 'react'
import { useRouter } from 'next/navigation'
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card'
import { Button } from '@/components/ui/button'
import { Input } from '@/components/ui/input'
import { Label } from '@/components/ui/label'
import { Textarea } from '@/components/ui/textarea'
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from '@/components/ui/select'
import { Checkbox } from '@/components/ui/checkbox'
import { deliveryAPI } from '@/lib/api'
import { useToast } from '@/hooks/use-toast'
import { ArrowLeftIcon, MapPinIcon, PackageIcon } from 'lucide-react'

const deliverySchema = z.object({
  pickup_address: z.string().min(1, 'Pickup address is required'),
  pickup_lat: z.number().min(-90).max(90),
  pickup_lng: z.number().min(-180).max(180),
  delivery_address: z.string().min(1, 'Delivery address is required'),
  delivery_lat: z.number().min(-90).max(90),
  delivery_lng: z.number().min(-180).max(180),
  customer_name: z.string().optional(),
  customer_phone: z.string().optional(),
  package_weight: z.number().min(0.1).max(1000),
  package_value: z.number().min(0).max(10000),
  special_instructions: z.string().optional(),
  priority: z.enum(['low', 'normal', 'high', 'urgent']),
  auto_assign: z.boolean().default(false),
})

type DeliveryForm = z.infer<typeof deliverySchema>

export default function CreateDeliveryPage() {
  const router = useRouter()
  const { toast } = useToast()
  const [isSubmitting, setIsSubmitting] = useState(false)

  const {
    register,
    handleSubmit,
    setValue,
    watch,
    formState: { errors },
  } = useForm<DeliveryForm>({
    resolver: zodResolver(deliverySchema),
    defaultValues: {
      package_weight: 1.0,
      package_value: 0,
      priority: 'normal',
      auto_assign: true,
      // Default NYC coordinates for demo
      pickup_lat: 40.7128,
      pickup_lng: -74.0060,
      delivery_lat: 40.7589,
      delivery_lng: -73.9851,
    },
  })

  const onSubmit = async (data: DeliveryForm) => {
    setIsSubmitting(true)
    try {
      const response = await deliveryAPI.create(data)
      
      toast({
        title: 'Success',
        description: 'Delivery created successfully',
      })

      router.push(`/deliveries/${response.data.id}`)
    } catch (error: any) {
      toast({
        title: 'Error',
        description: error.response?.data?.detail || 'Failed to create delivery',
        variant: 'destructive',
      })
    } finally {
      setIsSubmitting(false)
    }
  }

  const fillSampleData = () => {
    setValue('pickup_address', '123 Main St, New York, NY 10001')
    setValue('pickup_lat', 40.7128)
    setValue('pickup_lng', -74.0060)
    setValue('delivery_address', '456 Broadway, New York, NY 10013')
    setValue('delivery_lat', 40.7589)
    setValue('delivery_lng', -73.9851)
    setValue('customer_name', 'John Doe')
    setValue('customer_phone', '+1-555-0123')
    setValue('package_weight', 2.5)
    setValue('package_value', 50)
    setValue('special_instructions', 'Ring doorbell twice')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <Button
            variant="ghost"
            onClick={() => router.back()}
            className="mb-4"
          >
            <ArrowLeftIcon className="h-4 w-4 mr-2" />
            Back
          </Button>
          <h1 className="text-3xl font-bold text-gray-900">Create New Delivery</h1>
          <p className="mt-1 text-sm text-gray-500">
            Add a new delivery request to the system for fair assignment
          </p>
        </div>

        <form onSubmit={handleSubmit(onSubmit)} className="space-y-8">
          {/* Pickup Information */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <MapPinIcon className="h-5 w-5 mr-2" />
                Pickup Information
              </CardTitle>
              <CardDescription>
                Where should the driver pick up the package?
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="pickup_address">Pickup Address</Label>
                <Input
                  id="pickup_address"
                  placeholder="123 Main St, New York, NY 10001"
                  {...register('pickup_address')}
                />
                {errors.pickup_address && (
                  <p className="text-sm text-red-600 mt-1">{errors.pickup_address.message}</p>
                )}
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="pickup_lat">Latitude</Label>
                  <Input
                    id="pickup_lat"
                    type="number"
                    step="any"
                    placeholder="40.7128"
                    {...register('pickup_lat', { valueAsNumber: true })}
                  />
                  {errors.pickup_lat && (
                    <p className="text-sm text-red-600 mt-1">{errors.pickup_lat.message}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="pickup_lng">Longitude</Label>
                  <Input
                    id="pickup_lng"
                    type="number"
                    step="any"
                    placeholder="-74.0060"
                    {...register('pickup_lng', { valueAsNumber: true })}
                  />
                  {errors.pickup_lng && (
                    <p className="text-sm text-red-600 mt-1">{errors.pickup_lng.message}</p>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Delivery Information */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <MapPinIcon className="h-5 w-5 mr-2" />
                Delivery Information
              </CardTitle>
              <CardDescription>
                Where should the package be delivered?
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <Label htmlFor="delivery_address">Delivery Address</Label>
                <Input
                  id="delivery_address"
                  placeholder="456 Broadway, New York, NY 10013"
                  {...register('delivery_address')}
                />
                {errors.delivery_address && (
                  <p className="text-sm text-red-600 mt-1">{errors.delivery_address.message}</p>
                )}
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="delivery_lat">Latitude</Label>
                  <Input
                    id="delivery_lat"
                    type="number"
                    step="any"
                    placeholder="40.7589"
                    {...register('delivery_lat', { valueAsNumber: true })}
                  />
                  {errors.delivery_lat && (
                    <p className="text-sm text-red-600 mt-1">{errors.delivery_lat.message}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="delivery_lng">Longitude</Label>
                  <Input
                    id="delivery_lng"
                    type="number"
                    step="any"
                    placeholder="-73.9851"
                    {...register('delivery_lng', { valueAsNumber: true })}
                  />
                  {errors.delivery_lng && (
                    <p className="text-sm text-red-600 mt-1">{errors.delivery_lng.message}</p>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Package & Customer Information */}
          <Card>
            <CardHeader>
              <CardTitle className="flex items-center">
                <PackageIcon className="h-5 w-5 mr-2" />
                Package & Customer Details
              </CardTitle>
              <CardDescription>
                Information about the package and customer
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div className="grid grid-cols-2 gap-4">
                <div>
                  <Label htmlFor="customer_name">Customer Name</Label>
                  <Input
                    id="customer_name"
                    placeholder="John Doe"
                    {...register('customer_name')}
                  />
                </div>
                <div>
                  <Label htmlFor="customer_phone">Customer Phone</Label>
                  <Input
                    id="customer_phone"
                    placeholder="+1-555-0123"
                    {...register('customer_phone')}
                  />
                </div>
              </div>

              <div className="grid grid-cols-3 gap-4">
                <div>
                  <Label htmlFor="package_weight">Weight (lbs)</Label>
                  <Input
                    id="package_weight"
                    type="number"
                    step="0.1"
                    min="0.1"
                    placeholder="2.5"
                    {...register('package_weight', { valueAsNumber: true })}
                  />
                  {errors.package_weight && (
                    <p className="text-sm text-red-600 mt-1">{errors.package_weight.message}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="package_value">Value ($)</Label>
                  <Input
                    id="package_value"
                    type="number"
                    min="0"
                    placeholder="50"
                    {...register('package_value', { valueAsNumber: true })}
                  />
                  {errors.package_value && (
                    <p className="text-sm text-red-600 mt-1">{errors.package_value.message}</p>
                  )}
                </div>
                <div>
                  <Label htmlFor="priority">Priority</Label>
                  <Select onValueChange={(value) => setValue('priority', value as any)}>
                    <SelectTrigger>
                      <SelectValue placeholder="Select priority" />
                    </SelectTrigger>
                    <SelectContent>
                      <SelectItem value="low">Low</SelectItem>
                      <SelectItem value="normal">Normal</SelectItem>
                      <SelectItem value="high">High</SelectItem>
                      <SelectItem value="urgent">Urgent</SelectItem>
                    </SelectContent>
                  </Select>
                </div>
              </div>

              <div>
                <Label htmlFor="special_instructions">Special Instructions</Label>
                <Textarea
                  id="special_instructions"
                  placeholder="Ring doorbell twice, leave at door if no answer..."
                  {...register('special_instructions')}
                />
              </div>

              <div className="flex items-center space-x-2">
                <Checkbox
                  id="auto_assign"
                  checked={watch('auto_assign')}
                  onCheckedChange={(checked) => setValue('auto_assign', !!checked)}
                />
                <Label htmlFor="auto_assign">
                  Auto-assign to best available driver using fairness algorithm
                </Label>
              </div>
            </CardContent>
          </Card>

          {/* Actions */}
          <div className="flex justify-between">
            <Button
              type="button"
              variant="outline"
              onClick={fillSampleData}
            >
              Fill Sample Data
            </Button>
            
            <div className="space-x-4">
              <Button
                type="button"
                variant="outline"
                onClick={() => router.back()}
              >
                Cancel
              </Button>
              <Button
                type="submit"
                disabled={isSubmitting}
              >
                {isSubmitting ? 'Creating...' : 'Create Delivery'}
              </Button>
            </div>
          </div>
        </form>
      </div>
    </div>
  )
}
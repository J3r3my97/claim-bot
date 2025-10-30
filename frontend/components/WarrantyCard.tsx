'use client'

import { Warranty } from '@/lib/supabase'
import { Calendar, DollarSign, AlertCircle, CheckCircle, Package } from 'lucide-react'
import { formatDistanceToNow } from 'date-fns'

interface WarrantyCardProps {
  warranty: Warranty
}

export default function WarrantyCard({ warranty }: WarrantyCardProps) {
  // Calculate warranty status
  const getWarrantyStatus = () => {
    if (!warranty.warranty_end_date) return 'unknown'

    const endDate = new Date(warranty.warranty_end_date)
    const now = new Date()
    const daysRemaining = Math.ceil((endDate.getTime() - now.getTime()) / (1000 * 60 * 60 * 24))

    if (daysRemaining < 0) return 'expired'
    if (daysRemaining <= 7) return 'urgent'
    if (daysRemaining <= 30) return 'warning'
    return 'active'
  }

  const status = getWarrantyStatus()

  const statusConfig = {
    expired: {
      color: 'bg-red-100 border-red-300',
      textColor: 'text-red-800',
      icon: AlertCircle,
      label: 'Expired'
    },
    urgent: {
      color: 'bg-orange-100 border-orange-300',
      textColor: 'text-orange-800',
      icon: AlertCircle,
      label: 'Expiring Soon'
    },
    warning: {
      color: 'bg-yellow-100 border-yellow-300',
      textColor: 'text-yellow-800',
      icon: Calendar,
      label: 'Active'
    },
    active: {
      color: 'bg-green-100 border-green-300',
      textColor: 'text-green-800',
      icon: CheckCircle,
      label: 'Active'
    },
    unknown: {
      color: 'bg-gray-100 border-gray-300',
      textColor: 'text-gray-800',
      icon: Package,
      label: 'Unknown'
    }
  }

  const config = statusConfig[status]
  const StatusIcon = config.icon

  return (
    <div className={`rounded-lg border-2 ${config.color} p-6 transition-all hover:shadow-lg`}>
      {/* Header */}
      <div className="flex items-start justify-between mb-4">
        <div className="flex-1">
          <h3 className="font-bold text-lg text-gray-900 mb-1">
            {warranty.brand ? `${warranty.brand} ${warranty.product_name}` : warranty.product_name}
          </h3>
          {warranty.model_number && (
            <p className="text-sm text-gray-600">Model: {warranty.model_number}</p>
          )}
        </div>
        <div className={`flex items-center gap-1 px-3 py-1 rounded-full ${config.color}`}>
          <StatusIcon className={`w-4 h-4 ${config.textColor}`} />
          <span className={`text-xs font-semibold ${config.textColor}`}>{config.label}</span>
        </div>
      </div>

      {/* Details */}
      <div className="space-y-2 mb-4">
        {warranty.purchase_date && (
          <div className="flex items-center gap-2 text-sm text-gray-700">
            <Calendar className="w-4 h-4 text-gray-500" />
            <span>Purchased: {new Date(warranty.purchase_date).toLocaleDateString()}</span>
          </div>
        )}

        {warranty.purchase_price && (
          <div className="flex items-center gap-2 text-sm text-gray-700">
            <DollarSign className="w-4 h-4 text-gray-500" />
            <span>Price: ${warranty.purchase_price.toFixed(2)}</span>
          </div>
        )}

        {warranty.store_name && (
          <div className="flex items-center gap-2 text-sm text-gray-700">
            <Package className="w-4 h-4 text-gray-500" />
            <span>Store: {warranty.store_name}</span>
          </div>
        )}
      </div>

      {/* Warranty Info */}
      {warranty.warranty_end_date && (
        <div className="pt-4 border-t border-gray-300">
          <div className="flex justify-between items-center">
            <span className="text-sm font-medium text-gray-700">Warranty expires:</span>
            <span className={`text-sm font-bold ${config.textColor}`}>
              {formatDistanceToNow(new Date(warranty.warranty_end_date), { addSuffix: true })}
            </span>
          </div>
          <p className="text-xs text-gray-500 mt-1">
            {new Date(warranty.warranty_end_date).toLocaleDateString()}
          </p>
        </div>
      )}

      {warranty.extended_warranty && (
        <div className="mt-3 px-3 py-1 bg-purple-100 text-purple-800 text-xs font-semibold rounded-full inline-block">
          Extended Warranty
        </div>
      )}
    </div>
  )
}

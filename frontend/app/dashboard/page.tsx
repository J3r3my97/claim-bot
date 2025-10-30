'use client'

import { useEffect, useState } from 'react'
import { supabase, Warranty, User } from '@/lib/supabase'
import WarrantyCard from '@/components/WarrantyCard'
import { Mail, Plus, Package, AlertTriangle, TrendingUp, LogOut } from 'lucide-react'

export default function Dashboard() {
  const [warranties, setWarranties] = useState<Warranty[]>([])
  const [user, setUser] = useState<User | null>(null)
  const [loading, setLoading] = useState(true)
  const [stats, setStats] = useState({
    total: 0,
    active: 0,
    expiring: 0,
    totalValue: 0
  })

  useEffect(() => {
    loadDashboard()
  }, [])

  const loadDashboard = async () => {
    try {
      // Get current user
      const { data: { user: authUser } } = await supabase.auth.getUser()

      if (!authUser) {
        window.location.href = '/'
        return
      }

      // Get user data
      const { data: userData } = await supabase
        .from('users')
        .select('*')
        .eq('id', authUser.id)
        .single()

      if (userData) {
        setUser(userData)
      }

      // Get warranties
      const { data: warrantiesData, error } = await supabase
        .from('warranties')
        .select('*')
        .eq('user_id', authUser.id)
        .order('created_at', { ascending: false })

      if (error) throw error

      setWarranties(warrantiesData || [])

      // Calculate stats
      const total = warrantiesData?.length || 0
      const now = new Date()

      const active = warrantiesData?.filter(w => {
        if (!w.warranty_end_date) return false
        return new Date(w.warranty_end_date) >= now
      }).length || 0

      const expiring = warrantiesData?.filter(w => {
        if (!w.warranty_end_date) return false
        const daysRemaining = Math.ceil((new Date(w.warranty_end_date).getTime() - now.getTime()) / (1000 * 60 * 60 * 24))
        return daysRemaining > 0 && daysRemaining <= 30
      }).length || 0

      const totalValue = warrantiesData?.reduce((sum, w) => sum + (w.purchase_price || 0), 0) || 0

      setStats({ total, active, expiring, totalValue })
    } catch (error) {
      console.error('Error loading dashboard:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleSignOut = async () => {
    await supabase.auth.signOut()
    window.location.href = '/'
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50 flex items-center justify-center">
        <div className="text-center">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
          <p className="mt-4 text-gray-600">Loading your warranties...</p>
        </div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 to-secondary-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 shadow-sm">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-3">
              <div className="bg-gradient-to-br from-primary-500 to-secondary-500 p-2 rounded-lg">
                <Package className="w-6 h-6 text-white" />
              </div>
              <div>
                <h1 className="text-2xl font-bold text-gray-900">Warranty Tracker</h1>
                <p className="text-sm text-gray-600">{user?.email}</p>
              </div>
            </div>
            <button
              onClick={handleSignOut}
              className="flex items-center gap-2 px-4 py-2 text-sm text-gray-700 hover:text-gray-900 hover:bg-gray-100 rounded-lg transition"
            >
              <LogOut className="w-4 h-4" />
              Sign Out
            </button>
          </div>
        </div>
      </header>

      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Forwarding Email Instructions */}
        <div className="bg-gradient-to-r from-primary-500 to-secondary-500 rounded-xl p-6 mb-8 text-white shadow-lg">
          <div className="flex items-start gap-4">
            <Mail className="w-8 h-8 flex-shrink-0 mt-1" />
            <div className="flex-1">
              <h2 className="text-xl font-bold mb-2">Your Forwarding Address</h2>
              <div className="bg-white/20 backdrop-blur-sm rounded-lg p-4 mb-3">
                <code className="text-lg font-mono break-all">
                  {user?.forward_email || 'Loading...'}
                </code>
              </div>
              <p className="text-white/90">
                Forward any receipt email to this address to automatically add warranties to your dashboard.
                Our AI will extract all the important details!
              </p>
            </div>
          </div>
        </div>

        {/* Stats Grid */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-6 mb-8">
          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-1">Total Warranties</p>
                <p className="text-3xl font-bold text-gray-900">{stats.total}</p>
              </div>
              <Package className="w-10 h-10 text-primary-500" />
            </div>
          </div>

          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-1">Active</p>
                <p className="text-3xl font-bold text-green-600">{stats.active}</p>
              </div>
              <TrendingUp className="w-10 h-10 text-green-500" />
            </div>
          </div>

          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-1">Expiring Soon</p>
                <p className="text-3xl font-bold text-orange-600">{stats.expiring}</p>
              </div>
              <AlertTriangle className="w-10 h-10 text-orange-500" />
            </div>
          </div>

          <div className="bg-white rounded-xl p-6 shadow-sm border border-gray-200">
            <div className="flex items-center justify-between">
              <div>
                <p className="text-sm text-gray-600 mb-1">Total Value</p>
                <p className="text-3xl font-bold text-primary-600">${stats.totalValue.toFixed(0)}</p>
              </div>
              <TrendingUp className="w-10 h-10 text-primary-500" />
            </div>
          </div>
        </div>

        {/* Warranties Grid */}
        <div className="mb-6">
          <h2 className="text-2xl font-bold text-gray-900 mb-4">Your Warranties</h2>

          {warranties.length === 0 ? (
            <div className="bg-white rounded-xl p-12 text-center shadow-sm border border-gray-200">
              <Package className="w-16 h-16 text-gray-400 mx-auto mb-4" />
              <h3 className="text-xl font-semibold text-gray-900 mb-2">No warranties yet</h3>
              <p className="text-gray-600 mb-6 max-w-md mx-auto">
                Forward your first receipt to <span className="font-mono text-primary-600">{user?.forward_email}</span> to get started!
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
              {warranties.map((warranty) => (
                <WarrantyCard key={warranty.id} warranty={warranty} />
              ))}
            </div>
          )}
        </div>
      </main>
    </div>
  )
}

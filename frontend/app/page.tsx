'use client'

import { useState } from 'react'
import { supabase } from '@/lib/supabase'
import { Mail, Shield, Bell, Zap, CheckCircle, Package, ArrowRight } from 'lucide-react'

export default function LandingPage() {
  const [email, setEmail] = useState('')
  const [loading, setLoading] = useState(false)
  const [message, setMessage] = useState('')

  const handleSignUp = async (e: React.FormEvent) => {
    e.preventDefault()
    setLoading(true)
    setMessage('')

    try {
      const { error } = await supabase.auth.signInWithOtp({
        email,
        options: {
          emailRedirectTo: `${window.location.origin}/dashboard`
        }
      })

      if (error) throw error

      setMessage('Check your email for the magic link to sign in!')
      setEmail('')
    } catch (error: any) {
      setMessage(error.message || 'An error occurred. Please try again.')
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-50 via-white to-secondary-50">
      {/* Hero Section */}
      <header className="container mx-auto px-4 py-8">
        <nav className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="bg-gradient-to-br from-primary-500 to-secondary-500 p-2 rounded-lg">
              <Package className="w-6 h-6 text-white" />
            </div>
            <span className="text-xl font-bold bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
              Warranty Tracker
            </span>
          </div>
        </nav>
      </header>

      <main>
        {/* Hero */}
        <section className="container mx-auto px-4 py-20 text-center">
          <h1 className="text-5xl md:text-6xl font-bold mb-6 leading-tight">
            Never Lose Money on
            <br />
            <span className="bg-gradient-to-r from-primary-600 to-secondary-600 bg-clip-text text-transparent">
              Expired Warranties
            </span>
          </h1>
          <p className="text-xl text-gray-600 mb-8 max-w-2xl mx-auto">
            Just forward your receipts. Our AI extracts warranty info and reminds you before they expire.
          </p>

          {/* Sign Up Form */}
          <div className="max-w-md mx-auto mb-12">
            <form onSubmit={handleSignUp} className="flex flex-col sm:flex-row gap-3">
              <input
                type="email"
                value={email}
                onChange={(e) => setEmail(e.target.value)}
                placeholder="Enter your email"
                required
                className="flex-1 px-6 py-4 rounded-xl border-2 border-gray-200 focus:border-primary-500 focus:outline-none text-lg"
              />
              <button
                type="submit"
                disabled={loading}
                className="bg-gradient-to-r from-primary-500 to-secondary-500 text-white px-8 py-4 rounded-xl font-semibold hover:shadow-lg transition-all disabled:opacity-50 flex items-center justify-center gap-2"
              >
                {loading ? 'Sending...' : 'Get Started'}
                <ArrowRight className="w-5 h-5" />
              </button>
            </form>

            {message && (
              <div className={`mt-4 p-4 rounded-lg ${message.includes('Check') ? 'bg-green-100 text-green-800' : 'bg-red-100 text-red-800'}`}>
                {message}
              </div>
            )}

            <p className="text-sm text-gray-500 mt-4">
              Free beta • No credit card required • Magic link sign-in
            </p>
          </div>

          {/* Demo Image Placeholder */}
          <div className="max-w-4xl mx-auto mt-12">
            <div className="bg-white rounded-2xl shadow-2xl p-8 border border-gray-200">
              <div className="bg-gradient-to-br from-primary-100 to-secondary-100 rounded-xl h-96 flex items-center justify-center">
                <div className="text-center">
                  <Package className="w-24 h-24 text-primary-500 mx-auto mb-4" />
                  <p className="text-gray-600 text-lg">Dashboard Preview</p>
                </div>
              </div>
            </div>
          </div>
        </section>

        {/* Features */}
        <section className="container mx-auto px-4 py-20">
          <h2 className="text-4xl font-bold text-center mb-16">How It Works</h2>

          <div className="grid md:grid-cols-3 gap-8 max-w-5xl mx-auto">
            <div className="text-center">
              <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
                <Mail className="w-8 h-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-bold mb-3">1. Forward Receipts</h3>
              <p className="text-gray-600">
                Get a unique email address. Forward any receipt from your inbox - Amazon, Best Buy, anywhere.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-secondary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
                <Zap className="w-8 h-8 text-secondary-600" />
              </div>
              <h3 className="text-xl font-bold mb-3">2. AI Extracts Info</h3>
              <p className="text-gray-600">
                Our AI reads your receipt and automatically extracts product details, warranty terms, and dates.
              </p>
            </div>

            <div className="text-center">
              <div className="bg-primary-100 w-16 h-16 rounded-full flex items-center justify-center mx-auto mb-6">
                <Bell className="w-8 h-8 text-primary-600" />
              </div>
              <h3 className="text-xl font-bold mb-3">3. Get Reminders</h3>
              <p className="text-gray-600">
                Receive email alerts 30 days and 7 days before warranties expire. Never miss a claim window.
              </p>
            </div>
          </div>
        </section>

        {/* Benefits */}
        <section className="bg-gradient-to-r from-primary-500 to-secondary-500 py-20">
          <div className="container mx-auto px-4">
            <h2 className="text-4xl font-bold text-center mb-16 text-white">Why Track Warranties?</h2>

            <div className="grid md:grid-cols-2 gap-8 max-w-4xl mx-auto">
              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-white">
                <CheckCircle className="w-10 h-10 mb-4" />
                <h3 className="text-xl font-bold mb-2">Save Money</h3>
                <p className="text-white/90">
                  Get repairs or replacements for free during warranty period. Don't pay out of pocket unnecessarily.
                </p>
              </div>

              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-white">
                <Shield className="w-10 h-10 mb-4" />
                <h3 className="text-xl font-bold mb-2">Peace of Mind</h3>
                <p className="text-white/90">
                  Know exactly what's covered and for how long. All your warranties in one secure place.
                </p>
              </div>

              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-white">
                <Zap className="w-10 h-10 mb-4" />
                <h3 className="text-xl font-bold mb-2">Effortless Tracking</h3>
                <p className="text-white/90">
                  No manual data entry. Just forward emails and let AI do the work. Takes seconds, not hours.
                </p>
              </div>

              <div className="bg-white/10 backdrop-blur-sm rounded-xl p-6 text-white">
                <Bell className="w-10 h-10 mb-4" />
                <h3 className="text-xl font-bold mb-2">Smart Reminders</h3>
                <p className="text-white/90">
                  Timely alerts mean you'll never miss filing a warranty claim again. Act before it's too late.
                </p>
              </div>
            </div>
          </div>
        </section>

        {/* CTA */}
        <section className="container mx-auto px-4 py-20 text-center">
          <h2 className="text-4xl font-bold mb-6">Ready to Track Your Warranties?</h2>
          <p className="text-xl text-gray-600 mb-8">
            Join the beta today. 100% free during our launch period.
          </p>

          <form onSubmit={handleSignUp} className="max-w-md mx-auto flex flex-col sm:flex-row gap-3">
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              placeholder="Enter your email"
              required
              className="flex-1 px-6 py-4 rounded-xl border-2 border-gray-200 focus:border-primary-500 focus:outline-none text-lg"
            />
            <button
              type="submit"
              disabled={loading}
              className="bg-gradient-to-r from-primary-500 to-secondary-500 text-white px-8 py-4 rounded-xl font-semibold hover:shadow-lg transition-all disabled:opacity-50"
            >
              {loading ? 'Sending...' : 'Get Started'}
            </button>
          </form>
        </section>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 py-8">
        <div className="container mx-auto px-4 text-center text-gray-600">
          <p>&copy; 2024 Warranty Tracker. Never miss a warranty again.</p>
        </div>
      </footer>
    </div>
  )
}

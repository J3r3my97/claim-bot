# Architecture Overview

## System Flow

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER JOURNEY                             │
└─────────────────────────────────────────────────────────────────┘

1. User forwards receipt email → unique@track.warrantykeeper.app
2. SendGrid receives email → Calls webhook
3. Backend processes with GPT-4 → Extracts warranty info
4. Saves to Supabase → Creates reminders
5. User sees warranty in dashboard
6. Cron job checks daily → Sends reminder emails


┌─────────────────────────────────────────────────────────────────┐
│                      COMPONENT DIAGRAM                           │
└─────────────────────────────────────────────────────────────────┘

                    ┌──────────────┐
                    │   Browser    │
                    │  (Frontend)  │
                    └──────┬───────┘
                           │
                           │ HTTPS
                           ▼
                    ┌──────────────┐
                    │   Next.js    │
                    │   (Port 3000)│
                    └──────┬───────┘
                           │
                    ┌──────┴───────┐
                    │              │
                    ▼              ▼
            ┌──────────────┐  ┌──────────────┐
            │  Supabase    │  │  FastAPI     │
            │   Auth       │  │  (Port 8000) │
            └──────────────┘  └──────┬───────┘
                    │                │
                    │                │
                    ▼                ▼
            ┌──────────────────────────────┐
            │      Supabase Database       │
            │  ┌────────┐  ┌────────────┐ │
            │  │ Users  │  │ Warranties │ │
            │  └────────┘  └────────────┘ │
            │  ┌────────────┐              │
            │  │ Reminders  │              │
            │  └────────────┘              │
            └──────────────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                   EMAIL PROCESSING FLOW                          │
└─────────────────────────────────────────────────────────────────┘

Receipt Email
    │
    ▼
SendGrid Inbound Parse
    │
    ▼
POST /webhook/email
    │
    ├──→ Extract email data
    │
    ├──→ Queue background task
    │
    └──→ Return 200 OK (immediately)

Background Task:
    │
    ├──→ Find user by forward_email
    │
    ├──→ Send to AI Processor
    │    │
    │    ├──→ GPT-4 extraction
    │    │
    │    ├──→ Enrich with defaults
    │    │
    │    └──→ Calculate reminder dates
    │
    ├──→ Save warranty to database
    │
    └──→ Create reminder records


┌─────────────────────────────────────────────────────────────────┐
│                    AI PROCESSING PIPELINE                        │
└─────────────────────────────────────────────────────────────────┘

Email Text
    │
    ▼
┌─────────────────────┐
│  GPT-4 Extraction   │
│                     │
│  Extracts:          │
│  • Product name     │
│  • Brand            │
│  • Purchase date    │
│  • Price            │
│  • Store            │
│  • Warranty period  │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│   Enrichment        │
│                     │
│  Adds:              │
│  • Standard warranty│
│  • End dates        │
│  • Credit card ext. │
└─────────┬───────────┘
          │
          ▼
┌─────────────────────┐
│  Reminder Calc      │
│                     │
│  Creates:           │
│  • 30-day reminder  │
│  • 7-day reminder   │
│  • Expiry notice    │
└─────────────────────┘


┌─────────────────────────────────────────────────────────────────┐
│                     DATABASE SCHEMA                              │
└─────────────────────────────────────────────────────────────────┘

users
├── id (UUID, PK)
├── email (unique)
├── forward_email (unique, auto-generated)
└── created_at

warranties
├── id (UUID, PK)
├── user_id (FK → users)
├── product_name
├── brand
├── model_number
├── purchase_date
├── purchase_price
├── store_name
├── warranty_end_date
├── warranty_months
├── extended_warranty
├── receipt_url
├── original_email (full text)
├── extracted_data (JSONB)
├── created_at
└── updated_at

reminders
├── id (UUID, PK)
├── warranty_id (FK → warranties)
├── reminder_date
├── reminder_type
├── sent (boolean)
└── sent_at


┌─────────────────────────────────────────────────────────────────┐
│                      SECURITY MODEL                              │
└─────────────────────────────────────────────────────────────────┘

Authentication:
  • Supabase Magic Links (passwordless)
  • JWT tokens in cookies
  • No passwords to manage

Authorization:
  • Row Level Security (RLS) policies
  • Users can only see their own data
  • Service key for backend operations

Data Privacy:
  • All data encrypted at rest (Supabase)
  • HTTPS for all connections
  • Email content stored securely


┌─────────────────────────────────────────────────────────────────┐
│                    DEPLOYMENT ARCHITECTURE                       │
└─────────────────────────────────────────────────────────────────┘

Production Setup:

Frontend (Vercel)
  • Next.js SSR/SSG
  • Edge network distribution
  • Auto-scaling
  └──→ https://warrantykeeper.app

Backend (Railway)
  • FastAPI container
  • Auto-deploy from Git
  • Environment variables
  └──→ https://api.warrantykeeper.app

Database (Supabase)
  • PostgreSQL managed
  • Auto-backups
  • Real-time subscriptions
  └──→ Global CDN

Email Services:
  • SendGrid (inbound parsing)
  • Resend (transactional emails)


┌─────────────────────────────────────────────────────────────────┐
│                   SCALING CONSIDERATIONS                         │
└─────────────────────────────────────────────────────────────────┘

Current MVP handles:
  • 100 users
  • 500 warranties
  • 100 emails/hour

To scale to 10,000 users:
  1. Add Redis queue for email processing
  2. Implement rate limiting
  3. Add CDN for static assets
  4. Database connection pooling
  5. Horizontal scaling of backend
  6. Implement caching layer


┌─────────────────────────────────────────────────────────────────┐
│                      MONITORING PLAN                             │
└─────────────────────────────────────────────────────────────────┘

Metrics to Track:
  • API response times
  • Email processing success rate
  • GPT-4 extraction accuracy
  • User sign-ups
  • Warranties tracked
  • Reminders sent

Tools:
  • Sentry for error tracking
  • Vercel Analytics for frontend
  • Railway metrics for backend
  • Supabase dashboard for database
  • PostHog for user analytics

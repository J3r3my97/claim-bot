# Warranty Tracker - AI-Powered Warranty Management

Never lose money on expired warranties again. Just forward your receipts and let AI do the rest.

## Features

- **Email-to-Warranty**: Forward receipts to your unique email address
- **AI Extraction**: GPT-4 automatically extracts product and warranty information
- **Smart Reminders**: Get notified 30 days and 7 days before warranties expire
- **Dashboard**: View all your warranties in one beautiful interface
- **Magic Link Auth**: Secure, passwordless authentication via Supabase

## Tech Stack

### Backend
- **FastAPI** - Modern Python web framework
- **OpenAI GPT-4** - AI-powered warranty extraction
- **Supabase** - Database, auth, and storage
- **SendGrid** - Inbound email parsing
- **Resend** - Transactional emails for reminders

### Frontend
- **Next.js 14** - React framework with App Router
- **Tailwind CSS** - Utility-first styling
- **Supabase Auth** - Passwordless authentication
- **TypeScript** - Type-safe development

## Getting Started

### Prerequisites

1. **Supabase Account** - Create a project at [supabase.com](https://supabase.com)
2. **OpenAI API Key** - Get from [platform.openai.com](https://platform.openai.com)
3. **SendGrid Account** - For email webhooks (optional for development)
4. **Resend Account** - For sending reminder emails (optional for development)

### Setup

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/claim-bot.git
cd claim-bot
```

2. **Setup Supabase Database**
   - Go to your Supabase project dashboard
   - Navigate to the SQL Editor
   - Run the schema from `backend/database/schema.sql`

3. **Configure Backend**
```bash
cd backend
cp .env.example .env
# Edit .env with your credentials
```

Required environment variables:
- `OPENAI_API_KEY` - Your OpenAI API key
- `SUPABASE_URL` - Your Supabase project URL
- `SUPABASE_SERVICE_KEY` - Supabase service role key
- `SUPABASE_ANON_KEY` - Supabase anon public key

4. **Configure Frontend**
```bash
cd frontend
cp .env.example .env.local
# Edit .env.local with your Supabase credentials
```

5. **Install Dependencies**

Backend:
```bash
cd backend
pip install -r requirements.txt
```

Frontend:
```bash
cd frontend
npm install
```

### Running Locally

#### Option 1: Docker (Recommended)

```bash
# From project root
docker-compose up
```

This starts:
- Backend API at http://localhost:8000
- Frontend at http://localhost:3000

#### Option 2: Manual

**Backend:**
```bash
cd backend
uvicorn api.main:app --reload --port 8000
```

**Frontend:**
```bash
cd frontend
npm run dev
```

### Testing Email Processing

Without SendGrid, you can test the email processing endpoint directly:

```bash
curl -X POST http://localhost:8000/webhook/email/test \
  -F "from_email=user@example.com" \
  -F "to_email=test123@track.warrantykeeper.app" \
  -F "subject=Your Amazon Receipt" \
  -F "text=Order Total: $299.99
Product: Sony WH-1000XM4 Headphones
Order Date: 2024-01-15
Store: Amazon"
```

## Project Structure

```
claim-bot/
├── backend/
│   ├── api/
│   │   ├── main.py              # FastAPI application
│   │   ├── models.py            # Pydantic models
│   │   └── email_handler.py     # Email webhook handler
│   ├── services/
│   │   ├── ai_processor.py      # GPT-4 extraction logic
│   │   └── reminder_service.py  # Email reminder service
│   └── database/
│       ├── schema.sql           # Database schema
│       └── queries.py           # Database operations
├── frontend/
│   ├── app/
│   │   ├── page.tsx            # Landing page
│   │   ├── dashboard/
│   │   │   └── page.tsx        # Dashboard
│   │   └── layout.tsx          # Root layout
│   ├── components/
│   │   └── WarrantyCard.tsx    # Warranty display component
│   └── lib/
│       └── supabase.ts         # Supabase client
└── docker-compose.yml
```

## API Endpoints

### Backend API (Port 8000)

- `GET /` - Health check
- `POST /webhook/email` - SendGrid webhook for receiving forwarded emails
- `POST /webhook/email/test` - Test endpoint for email processing (development)
- `GET /webhook/email/status` - Check email processing service status

## Deployment

### Backend (Railway)

```bash
cd backend
railway login
railway init
railway up
```

Set environment variables in Railway dashboard.

### Frontend (Vercel)

```bash
cd frontend
vercel --prod
```

Or connect your GitHub repo to Vercel for automatic deployments.

### SendGrid Setup

1. Go to SendGrid dashboard
2. Navigate to Settings → Inbound Parse
3. Add webhook URL: `https://your-api.railway.app/webhook/email`
4. Configure subdomain: `track.yourdomain.com`

## Environment Variables

### Backend
| Variable | Description | Required |
|----------|-------------|----------|
| OPENAI_API_KEY | OpenAI API key | Yes |
| SUPABASE_URL | Supabase project URL | Yes |
| SUPABASE_SERVICE_KEY | Supabase service key | Yes |
| RESEND_API_KEY | Resend API key for emails | For production |
| SENDGRID_API_KEY | SendGrid API key | For production |

### Frontend
| Variable | Description | Required |
|----------|-------------|----------|
| NEXT_PUBLIC_SUPABASE_URL | Supabase URL | Yes |
| NEXT_PUBLIC_SUPABASE_ANON_KEY | Supabase anon key | Yes |

## Features Roadmap

### MVP (Current)
- ✅ Email receipt forwarding
- ✅ AI warranty extraction
- ✅ Dashboard view
- ✅ Expiration reminders

### Future Enhancements
- 📱 Mobile app (React Native)
- 🔌 Browser extension for auto-capture
- 🤖 AI warranty claim assistance
- 💼 Business/team features
- 🔗 API for third-party integrations
- 📊 Advanced analytics

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

See LICENSE file for details.

## Support

For issues and questions, please open an issue on GitHub or contact support@warrantykeeper.app

---

**Made with ❤️ for people who hate losing money on expired warranties**

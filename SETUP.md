# Quick Setup Guide

Follow these steps to get your Warranty Tracker MVP running locally.

## 1. Setup Supabase (5 minutes)

1. Go to [supabase.com](https://supabase.com) and create a new project
2. Wait for the database to be ready
3. Go to SQL Editor and run the entire `backend/database/schema.sql` file
4. Go to Settings → API to get your credentials:
   - Project URL (looks like `https://xxxxx.supabase.co`)
   - `anon` public key
   - `service_role` key (keep this secret!)

## 2. Get OpenAI API Key (2 minutes)

1. Go to [platform.openai.com](https://platform.openai.com)
2. Create an API key
3. Add some credits to your account ($5 is enough for testing)

## 3. Configure Environment Variables (3 minutes)

**Backend:**
```bash
cd backend
cp .env.example .env
```

Edit `backend/.env` and add:
```bash
OPENAI_API_KEY=sk-your-key-here
SUPABASE_URL=https://your-project.supabase.co
SUPABASE_SERVICE_KEY=your-service-key
SUPABASE_ANON_KEY=your-anon-key
```

**Frontend:**
```bash
cd frontend
cp .env.example .env.local
```

Edit `frontend/.env.local` and add:
```bash
NEXT_PUBLIC_SUPABASE_URL=https://your-project.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=your-anon-key
```

## 4. Install Dependencies (5 minutes)

**Backend:**
```bash
cd backend
pip install -r requirements.txt
```

**Frontend:**
```bash
cd frontend
npm install
```

## 5. Run the Application (1 minute)

**Terminal 1 - Backend:**
```bash
cd backend
python -m uvicorn api.main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd frontend
npm run dev
```

## 6. Test It Out!

1. Open http://localhost:3000
2. Enter your email and click "Get Started"
3. Check your email for the magic link
4. Click the link to sign in
5. You'll see your dashboard with a unique forwarding email

## 7. Test Email Processing (Without SendGrid)

Create a test warranty by calling the test endpoint:

```bash
curl -X POST http://localhost:8000/webhook/email/test \
  -F "from_email=store@amazon.com" \
  -F "to_email=YOUR_FORWARDING_EMAIL_FROM_DASHBOARD" \
  -F "subject=Your Amazon Order Receipt" \
  -F "text=Thank you for your order!

Order Details:
Product: Sony WH-1000XM5 Wireless Headphones
Price: $399.99
Order Date: 2024-01-15
Store: Amazon

Your item comes with a standard 1-year manufacturer warranty.
Paid with Visa ending in 1234"
```

Replace `YOUR_FORWARDING_EMAIL_FROM_DASHBOARD` with the email shown in your dashboard.

Refresh your dashboard - you should see the warranty appear!

## Optional: Setup SendGrid for Real Email Forwarding

1. Create a SendGrid account (free tier is fine)
2. Go to Settings → Inbound Parse
3. Set hostname to your domain (or use SendGrid subdomain for testing)
4. Set webhook URL to your deployed backend: `https://your-api.railway.app/webhook/email`
5. Now you can actually forward real receipts!

## Optional: Setup Resend for Reminder Emails

1. Create account at [resend.com](https://resend.com)
2. Get API key
3. Add to backend `.env`:
   ```bash
   RESEND_API_KEY=re_your_key_here
   FROM_EMAIL=reminders@yourdomain.com
   ```

## Troubleshooting

### Backend won't start
- Make sure you're in the `backend` directory
- Check that all environment variables are set in `.env`
- Verify OpenAI API key is valid and has credits

### Frontend won't start
- Make sure you're in the `frontend` directory
- Delete `node_modules` and `.next` folders, then run `npm install` again
- Check that Supabase credentials are correct in `.env.local`

### Can't sign in
- Check that you ran the database schema in Supabase
- Verify Supabase URL and keys are correct
- Check that you clicked the magic link in your email (it expires after 1 hour)

### Warranty not appearing after test
- Check backend terminal for errors
- Verify the forwarding email matches the one in your dashboard
- Check Supabase dashboard → Table Editor → warranties to see if it was saved

## Next Steps

1. Deploy to production (see README.md for Railway + Vercel instructions)
2. Setup custom domain
3. Configure SendGrid for real email forwarding
4. Invite beta users!

## Support

Having issues? Check:
1. Backend logs in terminal
2. Frontend console (browser dev tools)
3. Supabase dashboard logs
4. GitHub issues

---

Happy warranty tracking! 🎉

from datetime import datetime, date, timedelta
from typing import List, Dict, Any, Optional
import os
import resend

from ..database.queries import WarrantyDatabase


class ReminderService:
    """Service for sending warranty expiration reminders"""

    def __init__(self):
        self.db = WarrantyDatabase()

        # Initialize email service (using Resend for simplicity)
        resend_api_key = os.getenv("RESEND_API_KEY")
        if resend_api_key:
            resend.api_key = resend_api_key

        self.from_email = os.getenv("FROM_EMAIL", "reminders@warrantykeeper.app")
        self.app_url = os.getenv("APP_URL", "https://warrantykeeper.app")

    async def check_and_send_reminders(self, target_date: Optional[date] = None) -> Dict[str, Any]:
        """
        Check for pending reminders and send them

        Args:
            target_date: Date to check reminders for (defaults to today)

        Returns:
            Dictionary with statistics about sent reminders
        """
        if target_date is None:
            target_date = datetime.now().date()

        print(f"Checking for reminders on {target_date}")

        try:
            # Get pending reminders
            pending_reminders = await self.db.get_pending_reminders(target_date)

            sent_count = 0
            failed_count = 0

            for reminder in pending_reminders:
                try:
                    # Extract warranty and user data
                    warranty = reminder.get('warranties')
                    if not warranty:
                        print(f"Warning: No warranty found for reminder {reminder['id']}")
                        continue

                    user = warranty.get('users')
                    if not user:
                        print(f"Warning: No user found for warranty {warranty['id']}")
                        continue

                    # Send reminder email
                    success = await self.send_reminder_email(
                        user_email=user['email'],
                        warranty=warranty,
                        reminder_type=reminder['reminder_type']
                    )

                    if success:
                        # Mark as sent
                        await self.db.mark_reminder_sent(reminder['id'])
                        sent_count += 1
                        print(f"Sent reminder for warranty: {warranty['product_name']}")
                    else:
                        failed_count += 1

                except Exception as e:
                    print(f"Error sending reminder {reminder['id']}: {e}")
                    failed_count += 1

            return {
                "date": target_date.isoformat(),
                "total_pending": len(pending_reminders),
                "sent": sent_count,
                "failed": failed_count
            }

        except Exception as e:
            print(f"Error checking reminders: {e}")
            return {
                "date": target_date.isoformat(),
                "error": str(e)
            }

    async def send_reminder_email(
        self,
        user_email: str,
        warranty: Dict[str, Any],
        reminder_type: str
    ) -> bool:
        """
        Send a reminder email to the user

        Args:
            user_email: User's email address
            warranty: Warranty data
            reminder_type: Type of reminder (expiring_soon, expiring_urgent, expired)

        Returns:
            True if email sent successfully
        """
        try:
            # Build email content based on reminder type
            subject, message = self._build_email_content(warranty, reminder_type)

            # Send email using Resend
            if os.getenv("RESEND_API_KEY"):
                params = {
                    "from": self.from_email,
                    "to": [user_email],
                    "subject": subject,
                    "html": message
                }

                response = resend.Emails.send(params)
                print(f"Email sent to {user_email}: {response}")
                return True
            else:
                # Fallback: just log the email
                print(f"[EMAIL] To: {user_email}")
                print(f"[EMAIL] Subject: {subject}")
                print(f"[EMAIL] Message: {message}")
                return True

        except Exception as e:
            print(f"Error sending email to {user_email}: {e}")
            return False

    def _build_email_content(self, warranty: Dict[str, Any], reminder_type: str) -> tuple[str, str]:
        """
        Build email subject and message

        Args:
            warranty: Warranty data
            reminder_type: Type of reminder

        Returns:
            Tuple of (subject, html_message)
        """
        product_name = warranty.get('product_name', 'Your product')
        brand = warranty.get('brand', '')
        warranty_end_date = warranty.get('warranty_end_date', '')

        product_display = f"{brand} {product_name}" if brand else product_name

        # Calculate days until expiration
        days_until = None
        if warranty_end_date:
            try:
                end_date = datetime.strptime(warranty_end_date, '%Y-%m-%d').date()
                days_until = (end_date - datetime.now().date()).days
            except ValueError:
                pass

        # Build content based on reminder type
        if reminder_type == 'expiring_urgent':
            subject = f"⚠️ {product_display} warranty expires in {days_until} days!"
            urgency = "urgent"
            message_intro = f"Your warranty is about to expire in just {days_until} days!"
        elif reminder_type == 'expiring_soon':
            subject = f"🔔 {product_display} warranty expires in 30 days"
            urgency = "moderate"
            message_intro = f"Your warranty will expire in approximately 30 days."
        else:  # expired
            subject = f"❌ {product_display} warranty has expired"
            urgency = "info"
            message_intro = "Your warranty has expired."

        # HTML email template
        html_message = f"""
<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
</head>
<body style="font-family: Arial, sans-serif; line-height: 1.6; color: #333; max-width: 600px; margin: 0 auto; padding: 20px;">
    <div style="background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); padding: 30px; border-radius: 10px 10px 0 0; text-align: center;">
        <h1 style="color: white; margin: 0; font-size: 24px;">Warranty Reminder</h1>
    </div>

    <div style="background: #f8f9fa; padding: 30px; border-radius: 0 0 10px 10px;">
        <h2 style="color: #667eea; margin-top: 0;">{product_display}</h2>

        <p style="font-size: 16px; margin: 20px 0;">
            <strong>{message_intro}</strong>
        </p>

        <div style="background: white; padding: 20px; border-radius: 8px; margin: 20px 0; border-left: 4px solid #667eea;">
            <p style="margin: 5px 0;"><strong>Product:</strong> {product_display}</p>
            {f'<p style="margin: 5px 0;"><strong>Purchase Date:</strong> {warranty.get("purchase_date", "N/A")}</p>' if warranty.get("purchase_date") else ''}
            {f'<p style="margin: 5px 0;"><strong>Store:</strong> {warranty.get("store_name", "N/A")}</p>' if warranty.get("store_name") else ''}
            <p style="margin: 5px 0;"><strong>Warranty Expires:</strong> {warranty_end_date}</p>
            {f'<p style="margin: 5px 0;"><strong>Days Remaining:</strong> {days_until}</p>' if days_until is not None else ''}
        </div>

        <div style="margin: 30px 0;">
            <h3 style="color: #333; font-size: 18px;">What to do next:</h3>
            <ul style="line-height: 1.8;">
                <li>Check if your product has any issues covered by warranty</li>
                <li>Review the warranty terms and conditions</li>
                <li>Contact the manufacturer if you need to file a claim</li>
                <li>Consider purchasing extended warranty if available</li>
            </ul>
        </div>

        <div style="text-align: center; margin: 30px 0;">
            <a href="{self.app_url}/dashboard" style="background: #667eea; color: white; padding: 12px 30px; text-decoration: none; border-radius: 5px; display: inline-block; font-weight: bold;">
                View in Dashboard
            </a>
        </div>

        <hr style="border: none; border-top: 1px solid #ddd; margin: 30px 0;">

        <p style="font-size: 12px; color: #666; text-align: center;">
            You're receiving this because you're tracking this warranty with Warranty Keeper.<br>
            <a href="{self.app_url}/settings" style="color: #667eea;">Manage notification preferences</a>
        </p>
    </div>
</body>
</html>
"""

        return subject, html_message

    async def create_warranty_reminders(self, warranty_id: str, warranty_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """
        Create all reminders for a new warranty

        Args:
            warranty_id: ID of the warranty
            warranty_data: Warranty information with reminder dates

        Returns:
            List of created reminders
        """
        reminders = warranty_data.get('reminders', [])
        created = []

        for reminder_config in reminders:
            reminder_data = {
                'warranty_id': warranty_id,
                'reminder_date': reminder_config['date'],
                'reminder_type': reminder_config['type']
            }

            reminder = await self.db.create_reminder(reminder_data)
            if reminder:
                created.append(reminder)

        return created

    async def get_upcoming_reminders(self, user_id: str, days: int = 30) -> List[Dict[str, Any]]:
        """
        Get upcoming reminders for a user

        Args:
            user_id: User ID
            days: Number of days to look ahead

        Returns:
            List of upcoming reminders
        """
        try:
            # Get user's warranties
            warranties = await self.db.get_user_warranties(user_id)

            upcoming = []
            target_date = (datetime.now() + timedelta(days=days)).date()

            for warranty in warranties:
                reminders = await self.db.get_warranty_reminders(warranty['id'])

                for reminder in reminders:
                    reminder_date = datetime.strptime(reminder['reminder_date'], '%Y-%m-%d').date()
                    if not reminder['sent'] and reminder_date <= target_date:
                        upcoming.append({
                            'reminder': reminder,
                            'warranty': warranty
                        })

            return upcoming

        except Exception as e:
            print(f"Error getting upcoming reminders: {e}")
            return []


# Function to run as a cron job
async def run_daily_reminder_check():
    """
    Main function to run daily as a cron job

    Can be called from a scheduler like:
    - Supabase cron functions
    - GitHub Actions scheduled workflow
    - External cron service (cron-job.org)
    """
    print(f"Running daily reminder check at {datetime.now()}")

    service = ReminderService()
    result = await service.check_and_send_reminders()

    print(f"Reminder check complete: {result}")
    return result

from typing import Optional, List, Dict, Any
from datetime import datetime, date
import os
from supabase import create_client, Client


class WarrantyDatabase:
    """Database operations for warranty tracking"""

    def __init__(self):
        supabase_url = os.getenv("SUPABASE_URL")
        supabase_key = os.getenv("SUPABASE_SERVICE_KEY") or os.getenv("SUPABASE_ANON_KEY")

        if not supabase_url or not supabase_key:
            raise ValueError("Supabase credentials not found in environment variables")

        self.client: Client = create_client(supabase_url, supabase_key)

    # User operations
    async def get_user_by_email(self, email: str) -> Optional[Dict[str, Any]]:
        """Get user by email address"""
        try:
            response = self.client.table('users').select('*').eq('email', email).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting user by email: {e}")
            return None

    async def get_user_by_forward_email(self, forward_email: str) -> Optional[Dict[str, Any]]:
        """Get user by their unique forwarding email"""
        try:
            response = self.client.table('users').select('*').eq('forward_email', forward_email).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting user by forward email: {e}")
            return None

    async def create_user(self, email: str) -> Optional[Dict[str, Any]]:
        """Create a new user"""
        try:
            response = self.client.table('users').insert({
                'email': email
            }).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating user: {e}")
            return None

    async def get_user_by_id(self, user_id: str) -> Optional[Dict[str, Any]]:
        """Get user by ID"""
        try:
            response = self.client.table('users').select('*').eq('id', user_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting user by ID: {e}")
            return None

    # Warranty operations
    async def create_warranty(self, warranty_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new warranty record"""
        try:
            response = self.client.table('warranties').insert(warranty_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating warranty: {e}")
            return None

    async def get_warranty(self, warranty_id: str) -> Optional[Dict[str, Any]]:
        """Get warranty by ID"""
        try:
            response = self.client.table('warranties').select('*').eq('id', warranty_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error getting warranty: {e}")
            return None

    async def get_user_warranties(self, user_id: str) -> List[Dict[str, Any]]:
        """Get all warranties for a user"""
        try:
            response = self.client.table('warranties').select('*').eq('user_id', user_id).order('created_at', desc=True).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting user warranties: {e}")
            return []

    async def update_warranty(self, warranty_id: str, updates: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Update a warranty record"""
        try:
            response = self.client.table('warranties').update(updates).eq('id', warranty_id).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error updating warranty: {e}")
            return None

    async def delete_warranty(self, warranty_id: str) -> bool:
        """Delete a warranty record"""
        try:
            self.client.table('warranties').delete().eq('id', warranty_id).execute()
            return True
        except Exception as e:
            print(f"Error deleting warranty: {e}")
            return False

    async def get_expiring_warranties(self, days: int = 30) -> List[Dict[str, Any]]:
        """Get warranties expiring within specified days"""
        try:
            from datetime import timedelta
            target_date = (datetime.now() + timedelta(days=days)).date()

            response = self.client.table('warranties').select('*, users(email)').lte('warranty_end_date', target_date.isoformat()).gte('warranty_end_date', datetime.now().date().isoformat()).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting expiring warranties: {e}")
            return []

    # Reminder operations
    async def create_reminder(self, reminder_data: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Create a new reminder"""
        try:
            response = self.client.table('reminders').insert(reminder_data).execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error creating reminder: {e}")
            return None

    async def get_pending_reminders(self, target_date: Optional[date] = None) -> List[Dict[str, Any]]:
        """Get reminders that need to be sent"""
        try:
            if target_date is None:
                target_date = datetime.now().date()

            response = self.client.table('reminders').select('*, warranties(*, users(email))').eq('sent', False).lte('reminder_date', target_date.isoformat()).execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting pending reminders: {e}")
            return []

    async def mark_reminder_sent(self, reminder_id: str) -> bool:
        """Mark a reminder as sent"""
        try:
            self.client.table('reminders').update({
                'sent': True,
                'sent_at': datetime.now().isoformat()
            }).eq('id', reminder_id).execute()
            return True
        except Exception as e:
            print(f"Error marking reminder as sent: {e}")
            return False

    async def get_warranty_reminders(self, warranty_id: str) -> List[Dict[str, Any]]:
        """Get all reminders for a specific warranty"""
        try:
            response = self.client.table('reminders').select('*').eq('warranty_id', warranty_id).order('reminder_date').execute()
            return response.data if response.data else []
        except Exception as e:
            print(f"Error getting warranty reminders: {e}")
            return []

    # Statistics and analytics
    async def get_user_statistics(self, user_id: str) -> Dict[str, Any]:
        """Get warranty statistics for a user"""
        try:
            warranties = await self.get_user_warranties(user_id)

            total_warranties = len(warranties)
            active_warranties = sum(1 for w in warranties if w.get('warranty_end_date') and datetime.strptime(w['warranty_end_date'], '%Y-%m-%d').date() >= datetime.now().date())
            expired_warranties = total_warranties - active_warranties

            total_value = sum(w.get('purchase_price', 0) or 0 for w in warranties)

            return {
                'total_warranties': total_warranties,
                'active_warranties': active_warranties,
                'expired_warranties': expired_warranties,
                'total_value': total_value
            }
        except Exception as e:
            print(f"Error getting user statistics: {e}")
            return {
                'total_warranties': 0,
                'active_warranties': 0,
                'expired_warranties': 0,
                'total_value': 0
            }

    # Duplicate detection
    async def find_similar_warranty(self, user_id: str, product_name: str, purchase_date: Optional[date] = None) -> Optional[Dict[str, Any]]:
        """Find similar warranty to avoid duplicates"""
        try:
            query = self.client.table('warranties').select('*').eq('user_id', user_id).eq('product_name', product_name)

            if purchase_date:
                query = query.eq('purchase_date', purchase_date.isoformat())

            response = query.execute()
            return response.data[0] if response.data else None
        except Exception as e:
            print(f"Error finding similar warranty: {e}")
            return None

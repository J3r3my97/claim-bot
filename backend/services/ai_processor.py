import openai
import json
from datetime import datetime, timedelta
from typing import Dict, Any, Optional
import os
import re


class AIProcessor:
    """Process receipts and extract warranty information using OpenAI GPT-4"""

    def __init__(self, openai_api_key: Optional[str] = None):
        self.api_key = openai_api_key or os.getenv("OPENAI_API_KEY")
        if not self.api_key:
            raise ValueError("OpenAI API key is required")

        self.client = openai.OpenAI(api_key=self.api_key)

        # Product category to standard warranty mapping (in months)
        self.warranty_defaults = {
            'electronics': 12,
            'appliances': 12,
            'furniture': 12,
            'clothing': 3,  # 90 days
            'tools': 36,
            'automotive': 36,
            'toys': 6,
            'home_goods': 12,
            'computers': 12,
            'phones': 12,
        }

        # Credit card extended warranty benefits (additional months)
        self.credit_card_extensions = {
            'amex': 12,
            'american express': 12,
            'visa': 12,
            'mastercard': 12,
            'discover': 12,
        }

    async def process_receipt(
        self,
        email_text: str,
        attachments: Optional[list] = None
    ) -> Dict[str, Any]:
        """
        Main processing function that orchestrates the extraction pipeline

        Args:
            email_text: The email body content
            attachments: List of attachment data (optional)

        Returns:
            Enriched warranty data dictionary
        """
        try:
            # Step 1: Extract basic info using AI
            extracted = await self.extract_warranty_info(email_text)

            # Step 2: Enrich with defaults and calculations
            enriched = self.enrich_warranty_data(extracted)

            # Step 3: Calculate reminder dates
            enriched['reminders'] = self.calculate_reminder_dates(enriched)

            return enriched

        except Exception as e:
            print(f"Error processing receipt: {e}")
            return self.get_empty_warranty_dict()

    async def extract_warranty_info(self, text: str) -> Dict[str, Any]:
        """
        Extract warranty information using GPT-4

        Args:
            text: Email or receipt text to extract from

        Returns:
            Dictionary with extracted warranty information
        """
        system_prompt = """You are an expert at extracting warranty and purchase information from receipts and emails.
Always return valid JSON with these fields (use null if not found):
- product_name: string (the main product purchased)
- brand: string (manufacturer/brand name)
- model_number: string (model or SKU)
- serial_number: string (serial number if present)
- purchase_date: string (YYYY-MM-DD format)
- purchase_price: number (total price paid)
- store_name: string (retailer name)
- warranty_months: number (only if explicitly mentioned in text)
- extended_warranty_purchased: boolean (true if extended warranty was bought)
- product_category: string (electronics/appliances/furniture/clothing/tools/automotive/toys/home_goods/computers/phones)
- payment_method: string (last 4 digits or card type if visible)

Be accurate and conservative - use null if you're not confident about a field."""

        user_prompt = f"""Extract warranty and purchase information from this receipt/email:

{text}

Return only valid JSON with the specified fields."""

        try:
            response = self.client.chat.completions.create(
                model="gpt-4-turbo-preview",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt}
                ],
                response_format={"type": "json_object"},
                temperature=0.1  # Low temperature for consistency
            )

            result = json.loads(response.choices[0].message.content)

            # Add confidence score (could be enhanced with actual confidence metrics)
            result['confidence_score'] = 0.85

            return result

        except Exception as e:
            print(f"AI extraction failed: {e}")
            # Fallback: try regex extraction for common patterns
            return self._fallback_extraction(text)

    def _fallback_extraction(self, text: str) -> Dict[str, Any]:
        """
        Fallback extraction using regex patterns for common receipt formats

        Args:
            text: Text to extract from

        Returns:
            Dictionary with extracted information
        """
        result = self.get_empty_warranty_dict()

        # Try to extract price
        price_patterns = [
            r'\$\s*(\d+\.?\d*)',
            r'Total[:\s]+\$?\s*(\d+\.?\d*)',
            r'Amount[:\s]+\$?\s*(\d+\.?\d*)'
        ]
        for pattern in price_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                try:
                    result['purchase_price'] = float(match.group(1))
                    break
                except ValueError:
                    pass

        # Try to extract date
        date_patterns = [
            r'(\d{4}-\d{2}-\d{2})',
            r'(\d{2}/\d{2}/\d{4})',
            r'(\d{1,2}/\d{1,2}/\d{2})'
        ]
        for pattern in date_patterns:
            match = re.search(pattern, text)
            if match:
                result['purchase_date'] = match.group(1)
                break

        # Common retailers
        retailers = ['Amazon', 'Best Buy', 'Target', 'Walmart', 'Apple', 'Home Depot', 'Lowes']
        for retailer in retailers:
            if retailer.lower() in text.lower():
                result['store_name'] = retailer
                break

        result['confidence_score'] = 0.5  # Lower confidence for fallback

        return result

    def enrich_warranty_data(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Add standard warranty periods and credit card benefits

        Args:
            data: Extracted warranty data

        Returns:
            Enriched data with calculated warranty dates
        """
        # Add standard warranty if not specified
        if not data.get('warranty_months'):
            category = data.get('product_category', 'electronics')
            data['warranty_months'] = self.warranty_defaults.get(category, 12)
            data['warranty_source'] = 'standard'
        else:
            data['warranty_source'] = 'explicit'

        # Calculate warranty end date
        if data.get('purchase_date'):
            try:
                # Parse date in various formats
                purchase_date_str = data['purchase_date']
                purchase = None

                # Try YYYY-MM-DD format
                try:
                    purchase = datetime.strptime(purchase_date_str, '%Y-%m-%d')
                except ValueError:
                    # Try MM/DD/YYYY format
                    try:
                        purchase = datetime.strptime(purchase_date_str, '%m/%d/%Y')
                    except ValueError:
                        # Try MM/DD/YY format
                        try:
                            purchase = datetime.strptime(purchase_date_str, '%m/%d/%y')
                        except ValueError:
                            pass

                if purchase:
                    # Calculate warranty end date
                    warranty_months = data.get('warranty_months', 12)
                    warranty_end = purchase + timedelta(days=warranty_months * 30)
                    data['warranty_end_date'] = warranty_end.strftime('%Y-%m-%d')

                    # Check for credit card extension
                    payment_method = data.get('payment_method', '').lower()
                    for card_type, extension_months in self.credit_card_extensions.items():
                        if card_type in payment_method:
                            extended_end = warranty_end + timedelta(days=extension_months * 30)
                            data['extended_warranty_end'] = extended_end.strftime('%Y-%m-%d')
                            data['credit_card_extension'] = True
                            break

            except Exception as e:
                print(f"Error calculating warranty dates: {e}")

        return data

    def calculate_reminder_dates(self, data: Dict[str, Any]) -> list:
        """
        Calculate when to send warranty expiration reminders

        Args:
            data: Enriched warranty data

        Returns:
            List of reminder configurations
        """
        reminders = []

        warranty_end_str = data.get('warranty_end_date')
        if not warranty_end_str:
            return reminders

        try:
            end_date = datetime.strptime(warranty_end_str, '%Y-%m-%d')
            product_name = data.get('product_name', 'Product')

            # 30 days before expiry
            reminder_30 = end_date - timedelta(days=30)
            if reminder_30 > datetime.now():
                reminders.append({
                    'date': reminder_30.strftime('%Y-%m-%d'),
                    'type': 'expiring_soon',
                    'message': f"{product_name} warranty expires in 30 days"
                })

            # 7 days before expiry
            reminder_7 = end_date - timedelta(days=7)
            if reminder_7 > datetime.now():
                reminders.append({
                    'date': reminder_7.strftime('%Y-%m-%d'),
                    'type': 'expiring_urgent',
                    'message': f"{product_name} warranty expires in 7 days!"
                })

            # Day of expiry
            reminders.append({
                'date': end_date.strftime('%Y-%m-%d'),
                'type': 'expired',
                'message': f"{product_name} warranty has expired"
            })

        except Exception as e:
            print(f"Error calculating reminder dates: {e}")

        return reminders

    def detect_credit_card(self, payment_text: str) -> Optional[str]:
        """
        Detect credit card type from payment method text

        Args:
            payment_text: Payment method description

        Returns:
            Credit card type or None
        """
        if not payment_text:
            return None

        payment_lower = payment_text.lower()

        for card_type in self.credit_card_extensions.keys():
            if card_type in payment_lower:
                return card_type

        # Check for card patterns (last 4 digits)
        if '****' in payment_text or 'xxxx' in payment_text or re.search(r'\d{4}', payment_text):
            return 'unknown_card'

        return None

    def get_empty_warranty_dict(self) -> Dict[str, Any]:
        """Return empty warranty structure with all expected fields"""
        return {
            'product_name': None,
            'brand': None,
            'model_number': None,
            'serial_number': None,
            'purchase_date': None,
            'purchase_price': None,
            'store_name': None,
            'warranty_months': None,
            'extended_warranty_purchased': False,
            'product_category': None,
            'payment_method': None,
            'confidence_score': 0.0
        }

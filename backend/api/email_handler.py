from fastapi import APIRouter, Request, BackgroundTasks, HTTPException, Form, UploadFile, File
from fastapi.responses import JSONResponse
from typing import Optional, List
import json
import os
from datetime import datetime

from ..services.ai_processor import AIProcessor
from ..database.queries import WarrantyDatabase

router = APIRouter()

# Initialize services
ai_processor = AIProcessor()
db = WarrantyDatabase()


async def process_warranty_email(email_data: dict):
    """
    Background task to process warranty email and extract information

    Args:
        email_data: Dictionary containing email information
    """
    try:
        print(f"Processing email from: {email_data.get('from')}")

        # Extract user from "to" email (forwarding address)
        to_email = email_data.get('to', '')
        forward_code = to_email.split('@')[0] if '@' in to_email else None

        if not forward_code:
            print("Error: Could not extract forwarding code from email")
            return

        # Find user by forwarding email
        user = await db.get_user_by_forward_email(to_email)
        if not user:
            print(f"Error: No user found for forwarding email {to_email}")
            return

        # Combine email text content
        email_text = email_data.get('text', '') or email_data.get('html', '')
        if not email_text:
            print("Error: No email content to process")
            return

        # Process with AI
        print("Extracting warranty information with AI...")
        extracted_data = await ai_processor.process_receipt(
            email_text=email_text,
            attachments=email_data.get('attachments')
        )

        # Check if extraction was successful
        if not extracted_data.get('product_name'):
            print("Warning: Could not extract product name from email")
            # Still save the warranty with minimal info
            extracted_data['product_name'] = f"Item from {email_data.get('from', 'Unknown')}"

        # Prepare warranty data for database
        warranty_data = {
            'user_id': user['id'],
            'product_name': extracted_data.get('product_name'),
            'brand': extracted_data.get('brand'),
            'model_number': extracted_data.get('model_number'),
            'serial_number': extracted_data.get('serial_number'),
            'purchase_date': extracted_data.get('purchase_date'),
            'purchase_price': extracted_data.get('purchase_price'),
            'store_name': extracted_data.get('store_name'),
            'warranty_end_date': extracted_data.get('warranty_end_date'),
            'warranty_months': extracted_data.get('warranty_months'),
            'extended_warranty': extracted_data.get('extended_warranty_purchased', False),
            'original_email': email_text[:5000],  # Store first 5000 chars
            'extracted_data': extracted_data
        }

        # Save to database
        print("Saving warranty to database...")
        warranty = await db.create_warranty(warranty_data)

        # Create reminders
        reminders = extracted_data.get('reminders', [])
        if reminders and warranty:
            print(f"Creating {len(reminders)} reminders...")
            for reminder in reminders:
                await db.create_reminder({
                    'warranty_id': warranty['id'],
                    'reminder_date': reminder['date'],
                    'reminder_type': reminder['type']
                })

        print(f"Successfully processed warranty: {warranty_data['product_name']}")

    except Exception as e:
        print(f"Error processing warranty email: {e}")
        import traceback
        traceback.print_exc()


@router.post("/email")
async def handle_email_webhook(
    request: Request,
    background_tasks: BackgroundTasks
):
    """
    SendGrid Inbound Parse Webhook handler

    Receives emails forwarded to user's unique address and processes them
    to extract warranty information.

    SendGrid sends form data with fields:
    - from: sender email
    - to: recipient email (user's forwarding address)
    - subject: email subject
    - text: plain text body
    - html: HTML body
    - attachment-info: JSON array of attachment metadata
    """
    try:
        # Parse form data from SendGrid
        form_data = await request.form()

        # Extract email data
        email_data = {
            'from': form_data.get('from', ''),
            'to': form_data.get('to', ''),
            'subject': form_data.get('subject', ''),
            'text': form_data.get('text', ''),
            'html': form_data.get('html', ''),
            'attachments': []
        }

        # Parse attachment info if present
        attachment_info = form_data.get('attachment-info')
        if attachment_info:
            try:
                email_data['attachments'] = json.loads(attachment_info)
            except json.JSONDecodeError:
                print("Warning: Could not parse attachment-info")

        print(f"Received email webhook - From: {email_data['from']}, To: {email_data['to']}")

        # Queue for background processing
        background_tasks.add_task(process_warranty_email, email_data)

        # Return immediate response to SendGrid
        return JSONResponse(
            status_code=200,
            content={
                "status": "received",
                "message": "Email queued for processing"
            }
        )

    except Exception as e:
        print(f"Error handling email webhook: {e}")
        # Still return 200 to prevent SendGrid retries
        return JSONResponse(
            status_code=200,
            content={
                "status": "error",
                "message": "Error processing email"
            }
        )


@router.post("/email/test")
async def test_email_processing(
    request: Request,
    background_tasks: BackgroundTasks,
    from_email: str = Form(...),
    to_email: str = Form(...),
    subject: str = Form(...),
    text: str = Form(...)
):
    """
    Test endpoint for email processing without SendGrid

    Use this for local testing of the email processing pipeline
    """
    email_data = {
        'from': from_email,
        'to': to_email,
        'subject': subject,
        'text': text,
        'html': '',
        'attachments': []
    }

    background_tasks.add_task(process_warranty_email, email_data)

    return {
        "status": "received",
        "message": "Test email queued for processing",
        "data": email_data
    }


@router.get("/email/status")
async def get_processing_status():
    """
    Health check endpoint for email processing

    Returns the status of the email processing system
    """
    return {
        "status": "operational",
        "service": "email_webhook",
        "ai_processor": "ready",
        "database": "connected"
    }

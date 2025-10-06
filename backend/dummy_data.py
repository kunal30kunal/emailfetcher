from datetime import date
from typing import List, Dict


def get_dummy_emails(start_date: date, end_date: date) -> List[Dict[str, str]]:
    dummy_emails = [
        {
            "name": "Alice Johnson",
            "email": "alice.johnson@example.com",
            "subject": "Project Update",
            "body": (
                "Hi team,\n\nHere’s the latest project update. "
                "We’ve completed the initial sprint and are moving into testing."
            ),
        },
        {
            "name": "Bob Smith",
            "email": "bob.smith@example.com",
            "subject": "Meeting Reminder",
            "body": (
                "Friendly reminder that our weekly sync is tomorrow at 10 AM.\n"
                "Please review the agenda in advance."
            ),
        },
        {
            "name": "Charlie Davis",
            "email": "charlie.davis@example.com",
            "subject": "Invoice Attached",
            "body": (
                "Good afternoon,\n\nPlease find attached the invoice for last month’s services. "
                "Let me know if there are any discrepancies."
            ),
        },
        {
            "name": "Dana Lee",
            "email": "dana.lee@example.com",
            "subject": "Welcome to the Team!",
            "body": (
                "Welcome aboard! We’re excited to have you with us. "
                "Please check your onboarding schedule and confirm your availability."
            ),
        },
    ]

    for e in dummy_emails:
        e.update({
            "start_date": str(start_date),
            "end_date": str(end_date),
            "emails_count": len(dummy_emails)
        })

    return dummy_emails

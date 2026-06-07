"""Notification service."""
from typing import Dict, Any, Optional, List
from app.core.config import settings
from loguru import logger
import httpx


class NotificationService:
    def __init__(self):
        self.email_enabled = bool(settings.SENDGRID_API_KEY)

    async def send_email(self, to: str, subject: str, html_content: str,
                          from_email: str = None) -> bool:
        """Send email via SendGrid."""
        if not self.email_enabled:
            logger.warning(f"Email not configured. Would send to {to}: {subject}")
            return False

        try:
            from sendgrid import SendGridAPIClient
            from sendgrid.helpers.mail import Mail

            sg = SendGridAPIClient(settings.SENDGRID_API_KEY)
            message = Mail(
                from_email=from_email or settings.SENDGRID_FROM_EMAIL,
                to_emails=to,
                subject=subject,
                html_content=html_content,
            )
            response = sg.send(message)
            logger.info(f"Email sent to {to}: {subject} (status: {response.status_code})")
            return response.status_code in (200, 201, 202)
        except Exception as e:
            logger.error(f"Failed to send email to {to}: {e}")
            return False

    async def send_verification_email(self, to: str, token: str) -> bool:
        """Send email verification."""
        url = f"{settings.APP_URL}/verify?token={token}"
        html = f"""
        <html><body>
        <h2>Welcome to ReviewHub!</h2>
        <p>Please verify your email by clicking the link below:</p>
        <a href="{url}" style="padding: 12px 24px; background: #6366f1; color: white; text-decoration: none; border-radius: 8px;">Verify Email</a>
        <p>If you didn't create an account, ignore this email.</p>
        </body></html>
        """
        return await self.send_email(to, "Verify your ReviewHub account", html)

    async def send_password_reset_email(self, to: str, token: str) -> bool:
        """Send password reset email."""
        url = f"{settings.APP_URL}/reset-password?token={token}"
        html = f"""
        <html><body>
        <h2>Password Reset</h2>
        <p>Click the link below to reset your password:</p>
        <a href="{url}" style="padding: 12px 24px; background: #6366f1; color: white; text-decoration: none; border-radius: 8px;">Reset Password</a>
        <p>This link expires in 24 hours.</p>
        </body></html>
        """
        return await self.send_email(to, "ReviewHub Password Reset", html)

    async def send_new_review_notification(self, to: str, org_name: str,
                                            rating: float, preview: str) -> bool:
        """Send new review notification to business owner."""
        stars = "⭐" * int(rating)
        html = f"""
        <html><body>
        <h2>New Review Received!</h2>
        <p>Your organization <strong>{org_name}</strong> received a new review:</p>
        <div style="border-left: 4px solid #6366f1; padding: 16px; background: #f9fafb;">
            <p style="font-size: 24px; margin: 0;">{stars}</p>
            <p style="color: #666; margin: 8px 0 0;">{preview}</p>
        </div>
        <a href="{settings.APP_URL}/dashboard" style="padding: 12px 24px; background: #6366f1; color: white; text-decoration: none; border-radius: 8px; display: inline-block; margin-top: 16px;">View in Dashboard</a>
        </body></html>
        """
        return await self.send_email(to, f"New {int(rating)}-star review for {org_name}", html)

    async def send_weekly_digest(self, to: str, org_name: str,
                                  stats: Dict[str, Any]) -> bool:
        """Send weekly digest email."""
        html = f"""
        <html><body>
        <h2>Weekly Review Digest - {org_name}</h2>
        <p>Here's your review activity for the past week:</p>
        <table style="width: 100%; border-collapse: collapse;">
            <tr><td style="padding: 8px; border: 1px solid #eee;">New Reviews</td>
                <td style="padding: 8px; border: 1px solid #eee;">{stats.get('new_reviews', 0)}</td></tr>
            <tr><td style="padding: 8px; border: 1px solid #eee;">Average Rating</td>
                <td style="padding: 8px; border: 1px solid #eee;">{stats.get('avg_rating', 0)}</td></tr>
            <tr><td style="padding: 8px; border: 1px solid #eee;">Response Rate</td>
                <td style="padding: 8px; border: 1px solid #eee;">{stats.get('response_rate', 0)}%</td></tr>
        </table>
        <a href="{settings.APP_URL}/dashboard" style="padding: 12px 24px; background: #6366f1; color: white; text-decoration: none; border-radius: 8px; display: inline-block; margin-top: 16px;">View Dashboard</a>
        </body></html>
        """
        return await self.send_email(to, f"Weekly Digest - {org_name}", html)

    async def send_invite_email(self, to: str, org_name: str, inviter_name: str,
                                 token: str) -> bool:
        """Send organization invite email."""
        url = f"{settings.APP_URL}/invite?token={token}"
        html = f"""
        <html><body>
        <h2>You've been invited to {org_name}</h2>
        <p>{inviter_name} invited you to join their organization on ReviewHub.</p>
        <a href="{url}" style="padding: 12px 24px; background: #6366f1; color: white; text-decoration: none; border-radius: 8px;">Accept Invitation</a>
        </body></html>
        """
        return await self.send_email(to, f"Invitation to join {org_name} on ReviewHub", html)

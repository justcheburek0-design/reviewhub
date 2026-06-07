"""Integration and webhook service."""
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.integration import Integration, IntegrationType, WebhookLog
from app.schemas.integration import IntegrationCreate, IntegrationUpdate
from app.core.security import verify_webhook_signature
from loguru import logger
import httpx
import json


class IntegrationService:
    def __init__(self, db: AsyncSession):
        self.db = db

    async def create_integration(self, org_id: int, data: IntegrationCreate) -> Integration:
        """Create a new integration."""
        integration = Integration(
            organization_id=org_id,
            integration_type=data.integration_type,
            name=data.name,
            config=json.dumps(data.config),
            is_active=True,
        )
        self.db.add(integration)
        await self.db.flush()
        logger.info(f"Integration created: {integration.id} ({data.integration_type}) for org {org_id}")
        return integration

    async def get_integration(self, integration_id: int, org_id: int) -> Optional[Integration]:
        """Get integration by ID."""
        result = await self.db.execute(
            select(Integration).where(
                Integration.id == integration_id,
                Integration.organization_id == org_id,
            )
        )
        return result.scalar_one_or_none()

    async def list_integrations(self, org_id: int) -> List[Integration]:
        """List all integrations for organization."""
        result = await self.db.execute(
            select(Integration).where(Integration.organization_id == org_id)
        )
        return list(result.scalars().all())

    async def update_integration(self, integration_id: int, org_id: int,
                                  data: IntegrationUpdate) -> Optional[Integration]:
        """Update integration."""
        integration = await self.get_integration(integration_id, org_id)
        if not integration:
            return None
        if data.name:
            integration.name = data.name
        if data.config:
            integration.config = json.dumps(data.config)
        if data.is_active is not None:
            integration.is_active = data.is_active
        return integration

    async def delete_integration(self, integration_id: int, org_id: int) -> bool:
        """Delete integration."""
        integration = await self.get_integration(integration_id, org_id)
        if not integration:
            return False
        await self.db.delete(integration)
        return True

    async def trigger_integration(self, integration_id: int, event_type: str,
                                   payload: Dict[str, Any]) -> bool:
        """Trigger an integration with event data."""
        integration = await self.get_integration(integration_id, 0)
        if not integration or not integration.is_active:
            return False

        config = json.loads(integration.config)
        start_time = datetime.utcnow()
        success = False
        response_status = None
        response_body = None
        error_message = None

        try:
            if integration.integration_type == IntegrationType.WEBHOOK:
                success, response_status, response_body = await self._send_webhook(
                    config, event_type, payload
                )
            elif integration.integration_type == IntegrationType.SLACK:
                success, response_status, response_body = await self._send_slack(
                    config, event_type, payload
                )
            elif integration.integration_type == IntegrationType.DISCORD:
                success, response_status, response_body = await self._send_discord(
                    config, event_type, payload
                )
            else:
                success = True  # No-op for unsupported types
                response_status = 200

            integration.last_triggered = datetime.utcnow()
            integration.trigger_count = (integration.trigger_count or 0) + 1
        except Exception as e:
            error_message = str(e)
            integration.error_count = (integration.error_count or 0) + 1
            integration.last_error = error_message
            logger.error(f"Integration {integration_id} failed: {e}")

        # Log the webhook call
        duration = int((datetime.utcnow() - start_time).total_seconds() * 1000)
        log = WebhookLog(
            integration_id=integration_id,
            event_type=event_type,
            payload=json.dumps(payload),
            response_status=response_status,
            response_body=response_body[:1000] if response_body else None,
            duration_ms=duration,
            success=success,
            error_message=error_message,
        )
        self.db.add(log)
        return success

    async def _send_webhook(self, config: dict, event_type: str,
                             payload: dict) -> tuple:
        """Send webhook request."""
        url = config.get("url")
        secret = config.get("secret", "")
        if not url:
            raise ValueError("Webhook URL not configured")

        body = json.dumps({"event": event_type, "data": payload, "timestamp": datetime.utcnow().isoformat()})
        signature = __import__("hmac").new(
            secret.encode(), body.encode(), __import__("hashlib").sha256
        ).hexdigest()

        async with httpx.AsyncClient(timeout=30) as client:
            response = await client.post(
                url,
                content=body,
                headers={
                    "Content-Type": "application/json",
                    "X-Signature": signature,
                    "X-Event-Type": event_type,
                    "User-Agent": "ReviewHub-Webhook/1.0",
                },
            )
            return (
                response.status_code < 400,
                response.status_code,
                response.text[:500],
            )

    async def _send_slack(self, config: dict, event_type: str,
                           payload: dict) -> tuple:
        """Send Slack notification."""
        webhook_url = config.get("webhook_url")
        if not webhook_url:
            raise ValueError("Slack webhook URL not configured")

        text = self._format_slack_message(event_type, payload)
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(webhook_url, json={"text": text})
            return response.status_code == 200, response.status_code, response.text[:500]

    async def _send_discord(self, config: dict, event_type: str,
                             payload: dict) -> tuple:
        """Send Discord notification."""
        webhook_url = config.get("webhook_url")
        if not webhook_url:
            raise ValueError("Discord webhook URL not configured")

        embed = self._format_discord_embed(event_type, payload)
        async with httpx.AsyncClient(timeout=15) as client:
            response = await client.post(webhook_url, json={"embeds": [embed]})
            return response.status_code in (200, 204), response.status_code, response.text[:500]

    def _format_slack_message(self, event_type: str, payload: dict) -> str:
        """Format Slack message."""
        if event_type == "review.submitted":
            return (f"New {payload.get('rating', '?')}-star review received!\n"
                    f"Rating: {'⭐' * int(payload.get('rating', 0))}\n"
                    f"Organization: {payload.get('org_id', 'unknown')}")
        return f"ReviewHub event: {event_type}"

    def _format_discord_embed(self, event_type: str, payload: dict) -> dict:
        """Format Discord embed."""
        color = 0x6366f1
        if event_type == "review.submitted":
            rating = payload.get("rating", 0)
            if rating >= 4:
                color = 0x10b981
            elif rating <= 2:
                color = 0xef4444
        return {
            "title": f"ReviewHub: {event_type}",
            "color": color,
            "fields": [{"name": k, "value": str(v)[:100]}
                       for k, v in payload.items()],
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def get_webhook_logs(self, integration_id: int, limit: int = 50) -> List[WebhookLog]:
        """Get webhook call logs."""
        result = await self.db.execute(
            select(WebhookLog).where(WebhookLog.integration_id == integration_id)
            .order_by(WebhookLog.created_at.desc()).limit(limit)
        )
        return list(result.scalars().all())

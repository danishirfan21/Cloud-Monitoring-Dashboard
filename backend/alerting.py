"""
Alerting module for handling webhook notifications
Supports Slack, Email, and custom notification channels
"""

import os
import json
import logging
import smtplib
from typing import Dict, List, Any
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from datetime import datetime
import aiohttp

logger = logging.getLogger(__name__)


class AlertNotifier:
    """Handles alert notifications to various channels"""

    def __init__(self):
        # Email configuration
        self.smtp_server = os.getenv("SMTP_SERVER", "smtp.gmail.com")
        self.smtp_port = int(os.getenv("SMTP_PORT", "587"))
        self.smtp_user = os.getenv("SMTP_USER", "")
        self.smtp_password = os.getenv("SMTP_PASSWORD", "")
        self.alert_email_from = os.getenv("ALERT_EMAIL_FROM", "alerts@example.com")
        self.alert_email_to = os.getenv("ALERT_EMAIL_TO", "admin@example.com")

        # Slack configuration
        self.slack_webhook_url = os.getenv("SLACK_WEBHOOK_URL", "")

        # Alert history
        self.alert_history: List[Dict[str, Any]] = []

    async def process_alertmanager_webhook(self, payload: Dict[str, Any]) -> Dict[str, str]:
        """
        Process webhook from Prometheus Alertmanager
        """
        try:
            alerts = payload.get("alerts", [])
            logger.info(f"Received {len(alerts)} alerts from Alertmanager")

            for alert in alerts:
                alert_data = self._parse_alert(alert)
                self.alert_history.append(alert_data)

                # Send notifications based on severity
                severity = alert_data.get("severity", "info")

                if severity in ["critical", "warning"]:
                    await self._send_notifications(alert_data)

            return {"status": "success", "alerts_processed": len(alerts)}

        except Exception as e:
            logger.error(f"Error processing alertmanager webhook: {e}")
            return {"status": "error", "message": str(e)}

    def _parse_alert(self, alert: Dict[str, Any]) -> Dict[str, Any]:
        """Parse alert data from Alertmanager format"""
        labels = alert.get("labels", {})
        annotations = alert.get("annotations", {})

        return {
            "alertname": labels.get("alertname", "Unknown"),
            "severity": labels.get("severity", "info"),
            "instance": labels.get("instance", "N/A"),
            "component": labels.get("component", "N/A"),
            "status": alert.get("status", "firing"),
            "summary": annotations.get("summary", "No summary available"),
            "description": annotations.get("description", "No description available"),
            "starts_at": alert.get("startsAt", ""),
            "ends_at": alert.get("endsAt", ""),
            "timestamp": datetime.utcnow().isoformat(),
        }

    async def _send_notifications(self, alert_data: Dict[str, Any]):
        """Send notifications to configured channels"""
        # Send to Slack
        if self.slack_webhook_url:
            await self._send_slack_notification(alert_data)

        # Send email
        if self.smtp_user and self.smtp_password:
            await self._send_email_notification(alert_data)

    async def _send_slack_notification(self, alert_data: Dict[str, Any]):
        """Send alert to Slack webhook"""
        try:
            severity_emoji = {
                "critical": ":fire:",
                "warning": ":warning:",
                "info": ":information_source:",
            }

            emoji = severity_emoji.get(alert_data["severity"], ":bell:")
            color = {
                "critical": "#FF0000",
                "warning": "#FFA500",
                "info": "#0000FF",
            }.get(alert_data["severity"], "#808080")

            status_emoji = ":red_circle:" if alert_data["status"] == "firing" else ":green_circle:"

            slack_payload = {
                "text": f"{emoji} {alert_data['alertname']} - {alert_data['status'].upper()}",
                "attachments": [
                    {
                        "color": color,
                        "fields": [
                            {
                                "title": "Alert",
                                "value": alert_data["alertname"],
                                "short": True,
                            },
                            {
                                "title": "Severity",
                                "value": alert_data["severity"].upper(),
                                "short": True,
                            },
                            {
                                "title": "Status",
                                "value": f"{status_emoji} {alert_data['status']}",
                                "short": True,
                            },
                            {
                                "title": "Component",
                                "value": alert_data["component"],
                                "short": True,
                            },
                            {
                                "title": "Summary",
                                "value": alert_data["summary"],
                                "short": False,
                            },
                            {
                                "title": "Description",
                                "value": alert_data["description"],
                                "short": False,
                            },
                        ],
                        "footer": "Cloud Monitoring Dashboard",
                        "ts": int(datetime.utcnow().timestamp()),
                    }
                ],
            }

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    self.slack_webhook_url, json=slack_payload
                ) as response:
                    if response.status == 200:
                        logger.info(f"Slack notification sent for {alert_data['alertname']}")
                    else:
                        logger.error(f"Failed to send Slack notification: {response.status}")

        except Exception as e:
            logger.error(f"Error sending Slack notification: {e}")

    async def _send_email_notification(self, alert_data: Dict[str, Any]):
        """Send alert via email"""
        try:
            subject = f"[{alert_data['severity'].upper()}] {alert_data['alertname']}"

            html_body = f"""
            <html>
                <head>
                    <style>
                        body {{ font-family: Arial, sans-serif; }}
                        .alert-box {{
                            border: 2px solid {'#FF0000' if alert_data['severity'] == 'critical' else '#FFA500'};
                            padding: 20px;
                            margin: 20px 0;
                            border-radius: 5px;
                        }}
                        .alert-header {{
                            font-size: 20px;
                            font-weight: bold;
                            margin-bottom: 10px;
                        }}
                        .alert-field {{
                            margin: 10px 0;
                        }}
                        .alert-label {{
                            font-weight: bold;
                            color: #333;
                        }}
                        .alert-value {{
                            color: #666;
                        }}
                    </style>
                </head>
                <body>
                    <div class="alert-box">
                        <div class="alert-header">
                            Alert: {alert_data['alertname']}
                        </div>
                        <div class="alert-field">
                            <span class="alert-label">Severity:</span>
                            <span class="alert-value">{alert_data['severity'].upper()}</span>
                        </div>
                        <div class="alert-field">
                            <span class="alert-label">Status:</span>
                            <span class="alert-value">{alert_data['status']}</span>
                        </div>
                        <div class="alert-field">
                            <span class="alert-label">Component:</span>
                            <span class="alert-value">{alert_data['component']}</span>
                        </div>
                        <div class="alert-field">
                            <span class="alert-label">Summary:</span>
                            <span class="alert-value">{alert_data['summary']}</span>
                        </div>
                        <div class="alert-field">
                            <span class="alert-label">Description:</span>
                            <span class="alert-value">{alert_data['description']}</span>
                        </div>
                        <div class="alert-field">
                            <span class="alert-label">Time:</span>
                            <span class="alert-value">{alert_data['timestamp']}</span>
                        </div>
                    </div>
                    <p style="color: #999; font-size: 12px;">
                        This is an automated alert from Cloud Monitoring Dashboard
                    </p>
                </body>
            </html>
            """

            msg = MIMEMultipart("alternative")
            msg["Subject"] = subject
            msg["From"] = self.alert_email_from
            msg["To"] = self.alert_email_to

            html_part = MIMEText(html_body, "html")
            msg.attach(html_part)

            # Send email (run in thread to avoid blocking)
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.smtp_user, self.smtp_password)
                server.send_message(msg)

            logger.info(f"Email notification sent for {alert_data['alertname']}")

        except Exception as e:
            logger.error(f"Error sending email notification: {e}")

    def get_alert_history(self, limit: int = 100) -> List[Dict[str, Any]]:
        """Get recent alert history"""
        return self.alert_history[-limit:]

    def get_alerts_by_severity(self, severity: str) -> List[Dict[str, Any]]:
        """Get alerts filtered by severity"""
        return [alert for alert in self.alert_history if alert["severity"] == severity]

    def get_active_alerts(self) -> List[Dict[str, Any]]:
        """Get currently firing alerts"""
        return [alert for alert in self.alert_history if alert["status"] == "firing"]


# Global instance
alert_notifier = AlertNotifier()

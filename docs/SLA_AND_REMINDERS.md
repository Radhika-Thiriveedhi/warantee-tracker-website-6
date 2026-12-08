# Expiry Reminders & SLA Alerts

- **30-Day Reminder Flag (`reminder_sent_30`)**: Prevents duplicate upcoming expiration notifications when warranties cross the 30-day window.
- **7-Day Urgent Flag (`reminder_sent_7`)**: Escalates urgent upcoming warranty expiration one week before coverage ends.
- **Health Score (`calculate_warranty_health_score`)**: Computes portfolio readiness (`1.0` per active policy, `0.5` per expiring policy, `0.0` per expired policy).

## Troubleshooting Reminder Scans
- Verify `reminder_sent_30` and `reminder_sent_7` flags before expecting duplicate alerts.
- Trigger manual sync safely via `POST /warranties/run-reminders` (idempotent per window).


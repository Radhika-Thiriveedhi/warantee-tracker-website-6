# Warranty & Claim State Machine

## Valid Status Transitions (`ALLOWED_CLAIM_TRANSITIONS`)
- `Submitted` -> `Under Review`, `Approved`, `Rejected`, `Cancelled`
- `Under Review` -> `Approved`, `In Progress`, `Rejected`, `Cancelled`
- `Approved` -> `In Progress`, `Resolved`, `Rejected`
- `In Progress` -> `Resolved`, `Approved`, `Rejected`
- `Rejected` -> `Under Review`

## SLA Resolution Targets (`app/utils/sla.py`)
- **Urgent**: 24 hours
- **High**: 48 hours
- **Medium**: 96 hours
- **Low**: 168 hours

"""Domain constants and enumerations for ClaimMate."""

ROLE_CUSTOMER = "customer"
ROLE_PROVIDER = "provider"
ROLE_ADMIN = "admin"

VALID_ROLES = (ROLE_CUSTOMER, ROLE_PROVIDER, ROLE_ADMIN)

ROLE_LABELS = {
    ROLE_CUSTOMER: "Customer",
    ROLE_PROVIDER: "Service Provider",
    ROLE_ADMIN: "Administrator",
}

PRODUCT_CONDITIONS = ("New", "Refurbished", "Open Box")

WARRANTY_TYPES = (
    "Manufacturer",
    "Extended",
    "Retailer Protection",
    "Accidental Damage",
)

WARRANTY_STATUS_ACTIVE = "Active"
WARRANTY_STATUS_EXPIRING = "Expiring Soon"
WARRANTY_STATUS_EXPIRED = "Expired"

DOCUMENT_TYPES = (
    "Invoice",
    "Warranty Certificate",
    "Receipt",
    "Product Photo",
    "Claim Photo",
    "Diagnostic Report",
)

DOCUMENT_SUBFOLDER_MAP = {
    "Invoice": "invoices",
    "Receipt": "invoices",
    "Warranty Certificate": "warranty_documents",
    "Diagnostic Report": "warranty_documents",
    "Product Photo": "product_images",
    "Claim Photo": "claim_attachments",
}

CLAIM_TYPES = ("Repair", "Replacement", "Inspection", "Refund")

ISSUE_CATEGORIES = (
    "Display / Screen",
    "Battery / Power",
    "Hardware Failure",
    "Motor / Mechanical",
    "Audio / Connectivity",
    "Software / Firmware",
    "Physical / Accidental",
    "Other",
)

CLAIM_PRIORITIES = ("Low", "Medium", "High", "Urgent")

CLAIM_STATUS_SUBMITTED = "Submitted"
CLAIM_STATUS_UNDER_REVIEW = "Under Review"
CLAIM_STATUS_APPROVED = "Approved"
CLAIM_STATUS_IN_PROGRESS = "In Progress"
CLAIM_STATUS_RESOLVED = "Resolved"
CLAIM_STATUS_REJECTED = "Rejected"
CLAIM_STATUS_CANCELLED = "Cancelled"

CLAIM_STATUSES = (
    CLAIM_STATUS_SUBMITTED,
    CLAIM_STATUS_UNDER_REVIEW,
    CLAIM_STATUS_APPROVED,
    CLAIM_STATUS_IN_PROGRESS,
    CLAIM_STATUS_RESOLVED,
    CLAIM_STATUS_REJECTED,
    CLAIM_STATUS_CANCELLED,
)

# Ordered core workflow milestones shown on progress tracker
CLAIM_WORKFLOW_STEPS = (
    CLAIM_STATUS_SUBMITTED,
    CLAIM_STATUS_UNDER_REVIEW,
    CLAIM_STATUS_APPROVED,
    CLAIM_STATUS_IN_PROGRESS,
    CLAIM_STATUS_RESOLVED,
)

# Valid forward/administrative transitions
ALLOWED_CLAIM_TRANSITIONS = {
    CLAIM_STATUS_SUBMITTED: {
        CLAIM_STATUS_UNDER_REVIEW,
        CLAIM_STATUS_APPROVED,
        CLAIM_STATUS_REJECTED,
        CLAIM_STATUS_CANCELLED,
    },
    CLAIM_STATUS_UNDER_REVIEW: {
        CLAIM_STATUS_APPROVED,
        CLAIM_STATUS_IN_PROGRESS,
        CLAIM_STATUS_REJECTED,
        CLAIM_STATUS_CANCELLED,
    },
    CLAIM_STATUS_APPROVED: {
        CLAIM_STATUS_IN_PROGRESS,
        CLAIM_STATUS_RESOLVED,
        CLAIM_STATUS_REJECTED,
    },
    CLAIM_STATUS_IN_PROGRESS: {
        CLAIM_STATUS_RESOLVED,
        CLAIM_STATUS_APPROVED,
        CLAIM_STATUS_REJECTED,
    },
    CLAIM_STATUS_RESOLVED: set(),
    CLAIM_STATUS_REJECTED: {CLAIM_STATUS_UNDER_REVIEW},
    CLAIM_STATUS_CANCELLED: set(),
}

PROVIDER_DECISIONS = ("Pending", "Accepted", "Rejected")

SERVICE_TYPES = (
    "Warranty Repair",
    "Replacement",
    "Diagnostic",
    "Parts Replaced",
    "Preventive Maintenance",
)

ALLOWED_UPLOAD_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "webp"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

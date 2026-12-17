from typing import Set

ROLE_PERMISSIONS = {
    "admin": {"*"},
    "coordinator": {
        "departments:read", "departments:write",
        "faculty:read", "faculty:write",
        "rooms:read", "rooms:write",
        "laboratories:read", "laboratories:write",
        "equipment:read", "equipment:write",
        "courses:read", "courses:write",
        "batches:read", "batches:write",
        "schedules:read", "schedules:write",
        "simulations:read", "simulations:write",
        "conflicts:read",
    },
    "faculty": {
        "schedules:read:own",
        "notifications:read",
    },
    "student": {
        "schedules:read:own",
        "notifications:read",
    },
}


def has_permission(role: str, permission: str) -> bool:
    if role not in ROLE_PERMISSIONS:
        return False
    perms = ROLE_PERMISSIONS[role]
    if "*" in perms:
        return True
    return permission in perms
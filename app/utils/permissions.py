"""Permission utilities"""

from typing import List
from app.models.user import User
import json


PERMISSIONS = {
    "users.create": "Create users",
    "users.read": "View users",
    "users.update": "Update users",
    "users.delete": "Delete users",
    "users.manage_roles": "Assign roles to users",
    "roles.create": "Create roles",
    "roles.read": "View roles",
    "roles.update": "Update roles",
    "roles.delete": "Delete roles",
    "audit.read": "View audit logs",
    "settings.read": "View settings",
    "settings.update": "Update settings",
    "dashboard.read": "View dashboard",
    "companies.create": "Create companies",
    "companies.read": "View companies",
    "companies.update": "Update companies",
    "companies.delete": "Delete companies",
    "leads.create": "Create leads",
    "leads.read": "View leads",
    "leads.update": "Update leads",
    "leads.delete": "Delete leads",
    "demos.create": "Create demos",
    "demos.read": "View demos",
    "proposals.create": "Create proposals",
    "proposals.read": "View proposals",
    "proposals.update": "Update proposals",
}


def get_user_permissions(user: User) -> List[str]:
    """Get all permissions for a user"""
    if user.is_superuser:
        return list(PERMISSIONS.keys())
    permissions = set()
    for role in user.roles:
        if role.permissions:
            try:
                role_perms = json.loads(role.permissions)
                permissions.update(role_perms)
            except:
                pass
    return list(permissions)

"""User model"""

from sqlalchemy import Column, Integer, String, Boolean, Table, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from app.database.base import Base, TimestampMixin, SoftDeleteMixin, AuditMixin

user_roles = Table(
    'user_roles', Base.metadata,
    Column('user_id', Integer, ForeignKey('users.id', ondelete='CASCADE'), primary_key=True),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'), primary_key=True)
)


class User(Base, TimestampMixin, SoftDeleteMixin, AuditMixin):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, index=True, nullable=False)
    hashed_password = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    phone = Column(String(50))
    is_active = Column(Boolean, default=True, nullable=False)
    is_superuser = Column(Boolean, default=False, nullable=False)
    last_login = Column(DateTime(timezone=True))
    login_count = Column(Integer, default=0)
    
    roles = relationship("Role", secondary=user_roles, back_populates="users")
    audit_logs = relationship("AuditLog", back_populates="user")
    owned_leads = relationship("Lead", back_populates="owner")
    owned_campaigns = relationship("Campaign", back_populates="owner")
    managed_clients = relationship("Client", back_populates="owner")
    created_proposals = relationship("Proposal", back_populates="created_by")
    
    def has_permission(self, permission_name: str) -> bool:
        if self.is_superuser:
            return True
        import json
        for role in self.roles:
            if role.permissions:
                try:
                    perms = json.loads(role.permissions)
                    if permission_name in perms:
                        return True
                except:
                    continue
        return False


class Role(Base, TimestampMixin):
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False)
    display_name = Column(String(100))
    description = Column(String(255))
    permissions = Column(String(2000))
    is_system = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True, nullable=False)
    
    users = relationship("User", secondary=user_roles, back_populates="roles")

import datetime
import logging

from werkzeug.security import generate_password_hash

from app.main import db
from app.main.user_operations.user import User, Role
from app.main.user_operations.constants import access_roles
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)


def first_user(password):
    """Create the first super admin user."""
    existing = User.query.filter_by(email="admin@truemedinc.com").first()
    if existing:
        return
    password_hashed = generate_password_hash(password)
    new_user = User(
        email="admin@truemedinc.com",
        f_name="Admin",
        l_name="Super",
        pw=password_hashed,
        active=1,
        pending=0,
    )
    admin_role = Role.query.filter_by(name='admin').first()
    if admin_role:
        new_user.roles.append(admin_role)
    save_changes(new_user)


def find_or_create_roles():
    """Find or create access roles in the database."""
    for role_name in access_roles:
        existing = Role.query.filter_by(name=role_name).first()
        if not existing:
            db.session.add(Role(name=role_name))
    db.session.commit()


def find_roles(role_names):
    """Find role objects from a list of role name strings."""
    roles = []
    for role_name in role_names:
        role = Role.query.filter_by(name=role_name).first()
        if role:
            roles.append(role)
    return roles


def save_changes(data):
    db.session.add(data)
    db.session.commit()


def create_user(email, first_name, last_name, password, roles_list, organization=None, active=1, pending=0):
    """Create a new user with the given details."""
    password_hashed = generate_password_hash(password)
    new_user = User(
        email=email,
        f_name=first_name,
        l_name=last_name,
        pw=password_hashed,
        active=active,
        pending=pending,
    )
    roles = find_roles(roles_list)
    for role in roles:
        new_user.roles.append(role)
    if organization:
        new_user.organization.append(organization)
    save_changes(new_user)
    return new_user

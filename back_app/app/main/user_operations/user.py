import datetime
import uuid

from flask_login import UserMixin

from app.main import db
from app.main.common_models.model_template import ModelBuilder
from app.main.user_operations.user_access_connector import connector


roles_users = db.Table('roles_users',
                       db.Column('id', db.Integer(), primary_key=True),
                       db.Column('user_id', db.Integer(), db.ForeignKey('user.id')),
                       db.Column('role_id', db.Integer(), db.ForeignKey('role.id')))


class Role(db.Model):
    id = db.Column(db.Integer(), primary_key=True)
    name = db.Column(db.String(80), unique=True)
    description = db.Column(db.String(255))

    def __repr__(self):
        return self.name

    def __eq__(self, other):
        if isinstance(other, str):
            return self.name == other
        return super().__eq__(other)

    def __hash__(self):
        return hash(self.name)


class User(ModelBuilder, UserMixin, db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(255), unique=True)
    password = db.Column(db.String(255))
    first_name = db.Column(db.String(255))
    last_name = db.Column(db.String(255))
    last_login_at = db.Column(db.DateTime())
    current_login_at = db.Column(db.DateTime())
    login_count = db.Column(db.Integer)
    active = db.Column(db.Boolean())
    pending = db.Column(db.Boolean())
    roles = db.relationship('Role', secondary=roles_users,
                            backref=db.backref('users', lazy='dynamic'))
    organization = db.relationship('Organization', secondary=connector,
                                   backref=db.backref('organization', lazy='dynamic'))
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    public_id = db.Column(db.String(255))

    def __init__(self, email, f_name, l_name, pw, active=0, pending=1):
        self.email = email
        self.first_name = f_name
        self.last_name = l_name
        self.password = pw
        self.active = active
        self.pending = pending
        self.date_created = datetime.datetime.now()
        self.public_id = str(uuid.uuid4())

    @property
    def is_active(self):
        return bool(self.active)

    def has_role(self, role_name):
        """Check if user has a specific role."""
        return any(r.name == role_name for r in self.roles)

    def __repr__(self):
        return "<User %s>" % self.public_id

    def serialize(self, resource=None):
        return {
            'public_id': self.public_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'active': self.active,
            'role': [role.name for role in self.roles] if len(self.roles) > 0 else [],
        }

    def get_name(self, plural=False):
        return 'user' if plural is False else "users"

    def serialize_list(self) -> dict:
        return {
            'public_id': self.public_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'active': self.active,
        }

    def serialize_fKeys(self) -> dict:
        return {
            'public_id': self.public_id,
            'first_name': self.first_name,
            'last_name': self.last_name,
        }

    def serialize_single(self) -> dict:
        return {
            'public_id': self.public_id,
            'email': self.email,
            'first_name': self.first_name,
            'last_name': self.last_name,
            'active': self.active,
            'pending': self.pending,
            'role': [role.name for role in self.roles] if len(self.roles) > 0 else [],
            'organization': self.organization[0].name if len(self.organization) > 0 else None,
            'organization_id': self.organization[0].public_id if len(self.organization) > 0 else None,
        }

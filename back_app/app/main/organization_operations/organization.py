import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


class Organization(db.Model, ModelBuilder):
    """ Organization Model for storing organization related details """

    __tablename__ = "organization"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    email = db.Column(db.String(255), nullable=True)
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    brands = db.relationship('Brand', backref="orgs", lazy=True)
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    def __init__(self, name, description, email, date_created):
        self.name = name
        self.description = description
        self.email = email
        self.date_created = date_created
        self.public_id = str(uuid.uuid4())

    def __repr__(self):
        return "<Organization '{}'>".format(self.name)

    def serialize(self, resource=None):
        return {
            'organization_name': self.name,
        }

    def get_name(self, plural=False) -> str:
        return 'organization' if plural is False else 'organizations'

    def serialize_list(self) -> dict:
        return {
            'public_id': self.public_id,
            'name': self.name,
            'description': self.description,
        }

    def serialize_fKeys(self) -> dict:
        return {
            'public_id': self.public_id,
            'name': self.name,
        }

    def serialize_single(self) -> dict:
        return {
            'public_id': self.public_id,
            'name': self.name,
            'description': self.description,
            'email': self.email,
            'date_created': self.date_created,
            'active': self.active
        }

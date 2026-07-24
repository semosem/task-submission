import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


class Brand(db.Model, ModelBuilder):
    """ Brand Model for storing brand related details """

    __tablename__ = "brand"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    organization_id = db.Column(db.Integer, db.ForeignKey("organization.id"), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    def __init__(self, name, description, organization_id, date_created):
        self.name = name
        self.description = description
        self.organization_id = organization_id
        self.date_created = date_created
        self.public_id = str(uuid.uuid4())

    def __repr__(self):
        return "<Brand '{}'>".format(self.name)

    def serialize(self, resource=None):
        """Return object data in easily serializable format"""
        if resource == 'brand':
            return {
                'public_id': self.public_id,
                'name': self.name,
                'description': self.description,
            }
        else:
            return {
                'brand_name': self.name,
            }

    def get_name(self, plural=False) -> str:
        return 'brand' if plural is False else "brands"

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
        }

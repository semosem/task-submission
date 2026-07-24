import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


class Product(db.Model, ModelBuilder):
    """ Product Model for storing product related details """

    __tablename__ = "product"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    organisation_id = db.Column(db.Integer, db.ForeignKey("organization.id"), nullable=False)
    brand_id = db.Column(db.Integer, db.ForeignKey("brand.id"), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    def __init__(self, name, description, organisation_id, brand_id, date_created):
        self.name = name
        self.description = description
        self.organisation_id = organisation_id
        self.brand_id = brand_id
        self.date_created = date_created
        self.public_id = str(uuid.uuid4())

    def __repr__(self):
        return "<Product '{}'>".format(self.name)

    def serialize(self, resource=None):
        if resource == 'product':
            return {
                'public_id': self.public_id,
                'name': self.name,
                'description': self.description,
            }
        else:
            return {
                'product_name': self.name,
            }

    def get_name(self, plural=False) -> str:
        return 'product' if plural is False else "products"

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

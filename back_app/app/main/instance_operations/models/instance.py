import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


# Association table for the M2M relationship between InstanceGroup and Instance
instance_group_instance_associations = db.Table(
    'instance_group_instance_associations',
    db.Column('id', db.Integer, primary_key=True, autoincrement=True),
    db.Column('instance_group_id', db.Integer, db.ForeignKey('instance_group.id'), nullable=False),
    db.Column('instance_id', db.Integer, db.ForeignKey('instance.id'), nullable=False),
    db.Column('weight', db.Integer, default=0),  # Used for ordering instances within a group
)


class Instance(db.Model, ModelBuilder):
    """
    Instance Model — represents a single verification target / surface.
    Instances belong to a product and can be part of multiple instance groups via M2M.
    """

    __tablename__ = "instance"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    def __init__(self, name, description, product_id, date_created):
        self.name = name
        self.description = description
        self.product_id = product_id
        self.date_created = date_created
        self.public_id = str(uuid.uuid4())

    def __repr__(self):
        return "<Instance '{}'>".format(self.name)

    def serialize(self, resource=None):
        return {
            'instance_name': self.name,
        }

    def get_name(self, plural=False) -> str:
        return 'instance' if plural is False else "instances"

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

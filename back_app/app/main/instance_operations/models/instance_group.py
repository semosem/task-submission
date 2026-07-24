import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


class InstanceGroup(db.Model, ModelBuilder):
    """
    InstanceGroup Model — represents a SKU / group of instances.
    An instance group belongs to a product and organization.
    """

    __tablename__ = "instance_group"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.String(500), nullable=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=False)
    organization_id = db.Column(db.Integer, db.ForeignKey("organization.id"), nullable=False)
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    # Relationships
    instances = db.relationship(
        'Instance',
        secondary='instance_group_instance_associations',
        backref=db.backref('instance_groups', lazy='dynamic'),
        lazy=True
    )

    def __init__(self, name, description, product_id, organization_id, date_created):
        self.name = name
        self.description = description
        self.product_id = product_id
        self.organization_id = organization_id
        self.date_created = date_created
        self.public_id = str(uuid.uuid4())

    def __repr__(self):
        return "<InstanceGroup '{}'>".format(self.name)

    def serialize(self, resource=None):
        return {
            'instance_group_name': self.name,
        }

    def get_name(self, plural=False) -> str:
        return 'instance_group' if plural is False else "instance_groups"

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
            'instances': [i.serialize_list() for i in self.instances] if self.instances else [],
        }

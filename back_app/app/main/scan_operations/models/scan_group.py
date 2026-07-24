import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


class ScanGroup(db.Model, ModelBuilder):
    """
    ScanGroup Model — represents an inspection / collection of scans.
    A scan group belongs to an instance group and organization.
    """

    __tablename__ = "scan_group"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    instance_group_id = db.Column(db.Integer, db.ForeignKey("instance_group.id"), nullable=True)
    organization_id = db.Column(db.Integer, db.ForeignKey("organization.id"), nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=True)
    case_identifier = db.Column(db.String(255), nullable=True)
    status = db.Column(db.String(50), default='pending')
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    # Relationships
    scan_results = db.relationship('ScanResult', backref='scan_group', lazy=True)

    def __init__(self, instance_group_id, organization_id, user_id, case_identifier, date_created):
        self.instance_group_id = instance_group_id
        self.organization_id = organization_id
        self.user_id = user_id
        self.case_identifier = case_identifier
        self.date_created = date_created
        self.public_id = 'TM-' + str(uuid.uuid4())[:8]

    def __repr__(self):
        return "<ScanGroup '{}'>".format(self.public_id)

    def serialize(self, resource=None):
        return {
            'scan_group_id': self.public_id,
        }

    def get_name(self, plural=False) -> str:
        return 'scan_group' if plural is False else "scan_groups"

    def serialize_list(self) -> dict:
        return {
            'public_id': self.public_id,
            'case_identifier': self.case_identifier,
            'status': self.status,
            'date_created': str(self.date_created) if self.date_created else None,
        }

    def serialize_fKeys(self) -> dict:
        return {
            'public_id': self.public_id,
            'case_identifier': self.case_identifier,
        }

    def serialize_single(self) -> dict:
        return {
            'public_id': self.public_id,
            'case_identifier': self.case_identifier,
            'status': self.status,
            'date_created': str(self.date_created) if self.date_created else None,
            'scan_results': [sr.serialize_list() for sr in self.scan_results] if self.scan_results else [],
        }

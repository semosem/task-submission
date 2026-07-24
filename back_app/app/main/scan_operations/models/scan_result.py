import datetime
import uuid

from app.main import db
from app.main.common_models.model_template import ModelBuilder


class ScanResult(db.Model, ModelBuilder):
    """
    ScanResult Model — represents an individual scan within a scan group.
    A scan result belongs to a scan group and references an instance and product.
    """

    __tablename__ = "scan_result"

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    ticket_number = db.Column(db.String(255), unique=True, nullable=False)
    scan_group_id = db.Column(db.Integer, db.ForeignKey("scan_group.id"), nullable=False)
    instance_id = db.Column(db.Integer, db.ForeignKey("instance.id"), nullable=True)
    product_id = db.Column(db.Integer, db.ForeignKey("product.id"), nullable=True)
    score = db.Column(db.Float, nullable=True)
    result = db.Column(db.String(50), nullable=True)  # e.g. 'pass', 'fail', 'inconclusive'
    date_created = db.Column(db.DateTime, default=datetime.datetime.now())
    active = db.Column(db.Float, default=1)
    public_id = db.Column(db.String(255))

    def __init__(self, ticket_number, scan_group_id, instance_id, product_id, score, result, date_created):
        self.ticket_number = ticket_number
        self.scan_group_id = scan_group_id
        self.instance_id = instance_id
        self.product_id = product_id
        self.score = score
        self.result = result
        self.date_created = date_created
        self.public_id = str(uuid.uuid4())

    def __repr__(self):
        return "<ScanResult '{}'>".format(self.ticket_number)

    def serialize(self, resource=None):
        return {
            'ticket_number': self.ticket_number,
        }

    def get_name(self, plural=False) -> str:
        return 'scan_result' if plural is False else "scan_results"

    def serialize_list(self) -> dict:
        return {
            'public_id': self.public_id,
            'ticket_number': self.ticket_number,
            'score': self.score,
            'result': self.result,
            'date_created': str(self.date_created) if self.date_created else None,
        }

    def serialize_fKeys(self) -> dict:
        return {
            'public_id': self.public_id,
            'ticket_number': self.ticket_number,
        }

    def serialize_single(self) -> dict:
        return {
            'public_id': self.public_id,
            'ticket_number': self.ticket_number,
            'score': self.score,
            'result': self.result,
            'date_created': str(self.date_created) if self.date_created else None,
        }

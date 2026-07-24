import datetime
import uuid

from app.main import db
from app.main.scan_operations.models.scan_group import ScanGroup
from app.main.scan_operations.models.scan_result import ScanResult


def create_scan_group(instance_group_id, organization_id, user_id, case_identifier):
    """Create a scan group."""
    sg = ScanGroup(
        instance_group_id=instance_group_id,
        organization_id=organization_id,
        user_id=user_id,
        case_identifier=case_identifier,
        date_created=datetime.datetime.now(),
    )
    db.session.add(sg)
    db.session.commit()
    return sg


def create_scan_result(scan_group_id, instance_id, product_id, score, result):
    """Create a scan result within a scan group."""
    sr = ScanResult(
        ticket_number=str(uuid.uuid4())[:12],
        scan_group_id=scan_group_id,
        instance_id=instance_id,
        product_id=product_id,
        score=score,
        result=result,
        date_created=datetime.datetime.now(),
    )
    db.session.add(sr)
    db.session.commit()
    return sr

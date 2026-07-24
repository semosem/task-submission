import datetime
import logging

from app.main import db
from app.main.organization_operations.organization import Organization
from app.main.util.orm_custom_serializer import Serializer
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)


def get_org(id=None, orm=False, internal=False):
    """
    Get an organization by id.
    :param id: organization id (public_id or internal id)
    :param orm: if True, returns ORM object instead of serialized
    :param internal: if True, treats id as internal (integer) id
    :return: Organization or serialized dict
    """
    if internal:
        org = Organization.query.filter_by(id=id).filter(Organization.active == 1).first()
    else:
        org = Organization.query.filter_by(public_id=id).filter(Organization.active == 1).first()

    if orm:
        return org

    if org:
        return Serializer(org, Organization).serialize()
    return None


def external_to_internal(public_id):
    """Convert a public_id to internal id."""
    org = Organization.query.filter_by(public_id=public_id).first()
    if org:
        return org.id
    return None


def internal_to_external(internal_id):
    """Convert an internal id to public_id."""
    org = Organization.query.filter_by(id=internal_id).first()
    if org:
        return org.public_id
    return None

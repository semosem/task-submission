import datetime
import uuid
import logging

from flask_restx import abort
from flask_login import current_user

from app.main import db
from app.main.brand_operations.brand import Brand
from app.main.organization_operations import organization_services
from app.main.organization_operations.organization import Organization
from app.main.util.orm_custom_serializer import Serializer
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)


def new_brand(jsonData):
    """
    Create a new brand.
    :param jsonData: dict containing name, description, organization_id
    :return: Response
    """
    oid = None

    # Super admin can create brands for anyone
    if 'admin' in current_user.roles:
        oid = organization_services.get_org(id=jsonData.get('organization_id'), orm=True)
    # Anyone else should only be able to add within their own org
    else:
        oid = organization_services.get_org(id=current_user.organization[0].id, orm=True, internal=True)
        iid = organization_services.external_to_internal(jsonData.get('organization_id'))

        if oid.id != iid:
            return abort(403)

    if not oid:
        return abort(400)
    oid = oid.id

    new_br = Brand(
        name=jsonData.get('name'),
        description=jsonData.get('description'),
        organization_id=oid,
        date_created=datetime.datetime.now(),
    )
    save_changes(new_br)

    serialized = Serializer(new_br, Brand).serialize()
    return GenerateResponse(code=201, data=serialized).generate()


def get_all_brand(org_id=None):
    """Get all brands, optionally filtered by organization."""
    if not org_id:
        brands = db.session.query(Brand, Organization). \
            join(Organization, Organization.id == Brand.organization_id).filter(Brand.active == 1).all()
    else:
        brands = db.session.query(Brand, Organization). \
            join(Organization, Organization.id == Brand.organization_id). \
            filter(Organization.id == org_id).filter(Brand.active == 1).all()

    brands = Serializer(brands, Brand, as_list=True).serialize()
    return brands


def get_brands(filter_dict=None, org_id=None, page=1):
    """Get paginated list of brands with optional filtering."""
    base_query = db.session.query(Brand, Organization). \
        join(Organization, Organization.id == Brand.organization_id).filter(Brand.active == 1)

    if org_id:
        base_query = base_query.filter(Organization.id == org_id)

    if filter_dict:
        if 'name' in filter_dict.keys():
            base_query = base_query.filter(Brand.name.like("%%%s%%" % filter_dict['name']))
        if 'organization' in filter_dict.keys():
            base_query = base_query.filter(Organization.public_id == filter_dict['organization'])

    base_query = base_query.paginate(page=page, per_page=10, error_out=False)
    pages = base_query.pages
    brands = base_query.items
    total = base_query.total

    brands = Serializer(brands, Brand, as_list=True).serialize()
    return brands, pages, total


def get_by_id_orm(bid):
    """Get brand ORM object by public_id."""
    return Brand.query.filter_by(public_id=bid).filter(Brand.active == 1).first()


def get_by_id_orm_private(bid):
    """Get brand ORM object by internal id."""
    return Brand.query.filter_by(id=bid).filter(Brand.active == 1).first()


def get_by_id(bid):
    """Get brand by public_id, serialized."""
    brand = db.session.query(Brand, Organization). \
        join(Organization, Organization.id == Brand.organization_id). \
        filter(Brand.public_id == bid).filter(Brand.active == 1).first()
    if brand:
        brand = Serializer(brand, Brand, as_list=False).serialize()
    else:
        brand = None
    return brand


def get_by_org(oid):
    """Get brands by organization id (not serialized)."""
    return Brand.query.filter_by(organization_id=oid).filter(Brand.active == 1).all()


def update_brand(brand):
    """Commit brand updates to database."""
    db.session.commit()


def save_changes(data):
    """Add and commit new data to database."""
    db.session.add(data)
    db.session.commit()


def disable_by_id(bid):
    """Soft-delete a brand by setting active=0."""
    brand = Brand.query.filter_by(public_id=bid).filter_by(active=1).first()
    if brand:
        brand.active = 0
        db.session.commit()

        # Cascade disable to products
        from app.main.product_operations.services import product_services
        product_services.disable_by_parent([brand.id])

        return GenerateResponse(code=200).generate()
    return GenerateResponse(code=404).generate()


def disable_by_parent(ids):
    """Disable brands by parent organization ids."""
    Brand.query.filter(Brand.organization_id.in_(ids)).filter_by(active=1).update(
        {Brand.active: 0}, synchronize_session='fetch')
    db.session.commit()
    brands = Brand.query.filter(Brand.organization_id.in_(ids)).all()
    brand_ids = [b.id for b in brands]
    if brand_ids:
        from app.main.product_operations.services import product_services
        product_services.disable_by_parent(brand_ids)

import datetime
import logging

from flask_login import current_user

from app.main import db
from app.main.instance_operations.models.instance_group import InstanceGroup
from app.main.organization_operations import organization_services
from app.main.organization_operations.organization import Organization
from app.main.product_operations.models.product import Product
from app.main.product_operations.services import product_services
from app.main.util.orm_custom_serializer import Serializer
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)


def new_instance_group(jsonData):
    """Create a new instance group under a product's organization."""
    product = product_services.get_by_id_orm(jsonData.get('product_id'))
    if not product:
        return GenerateResponse(code=400, message="Product not found").generate()

    org_id = product.organisation_id

    # Non-admin users can only create within their own organization
    if 'admin' not in current_user.roles:
        oid = organization_services.get_org(id=current_user.organization[0].id, orm=True, internal=True)
        if oid.id != org_id:
            return GenerateResponse(code=403).generate()

    new_ig = InstanceGroup(
        name=jsonData.get('name'),
        description=jsonData.get('description'),
        product_id=product.id,
        organization_id=org_id,
        date_created=datetime.datetime.now(),
    )
    save_changes(new_ig)

    serialized = Serializer(new_ig, InstanceGroup).serialize()
    return GenerateResponse(code=201, data=serialized).generate()


def _base_query():
    """Base joined query for instance groups."""
    return db.session.query(InstanceGroup, Product, Organization). \
        join(Product, Product.id == InstanceGroup.product_id). \
        join(Organization, Organization.id == InstanceGroup.organization_id). \
        filter(InstanceGroup.active == 1)


def get_instance_groups(filter_dict=None, org_id=None, page=1):
    """Get paginated list of instance groups with optional filtering."""
    base_query = _base_query()

    if org_id:
        base_query = base_query.filter(Organization.id == org_id)

    if filter_dict:
        if 'name' in filter_dict.keys():
            base_query = base_query.filter(InstanceGroup.name.like("%%%s%%" % filter_dict['name']))
        if 'product' in filter_dict.keys():
            base_query = base_query.filter(Product.public_id == filter_dict['product'])
        if 'organization' in filter_dict.keys():
            base_query = base_query.filter(Organization.public_id == filter_dict['organization'])

    base_query = base_query.paginate(page=page, per_page=10, error_out=False)
    pages = base_query.pages
    groups = base_query.items
    total = base_query.total

    groups = Serializer(groups, InstanceGroup, as_list=True).serialize()
    return groups, pages, total


def get_by_id(gid):
    """Get instance group by public_id, serialized."""
    group = _base_query().filter(InstanceGroup.public_id == gid).first()
    if group:
        return Serializer(group, InstanceGroup, as_list=False).serialize()
    return None


def get_by_id_orm(gid):
    """Get instance group ORM object by public_id."""
    return InstanceGroup.query.filter_by(public_id=gid).filter(InstanceGroup.active == 1).first()


def update_instance_group(group):
    """Commit instance group updates to database."""
    db.session.commit()


def save_changes(data):
    """Add and commit new data to database."""
    db.session.add(data)
    db.session.commit()


def disable_by_id(gid):
    """Soft-delete an instance group by public_id."""
    group = InstanceGroup.query.filter_by(public_id=gid).filter_by(active=1).first()
    if group:
        group.active = 0
        db.session.commit()
        return GenerateResponse(code=200).generate()
    return GenerateResponse(code=404).generate()

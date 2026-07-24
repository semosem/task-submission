import datetime
import logging

from flask_login import current_user

from app.main import db
from app.main.instance_operations.models.instance import Instance, instance_group_instance_associations
from app.main.instance_operations.services import instance_group_services
from app.main.organization_operations import organization_services
from app.main.product_operations.models.product import Product
from app.main.product_operations.services import product_services
from app.main.util.orm_custom_serializer import Serializer
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)


def new_instance(jsonData):
    """Create a new instance under a product."""
    product = product_services.get_by_id_orm(jsonData.get('product_id'))
    if not product:
        return GenerateResponse(code=400, message="Product not found").generate()

    # Non-admin users can only create within their own organization
    if 'admin' not in current_user.roles:
        oid = organization_services.get_org(id=current_user.organization[0].id, orm=True, internal=True)
        if oid.id != product.organisation_id:
            return GenerateResponse(code=403).generate()

    new_inst = Instance(
        name=jsonData.get('name'),
        description=jsonData.get('description'),
        product_id=product.id,
        date_created=datetime.datetime.now(),
    )
    save_changes(new_inst)

    serialized = Serializer(new_inst, Instance).serialize()
    return GenerateResponse(code=201, data=serialized).generate()


def _base_query():
    """Base joined query for instances."""
    return db.session.query(Instance, Product). \
        join(Product, Product.id == Instance.product_id). \
        filter(Instance.active == 1)


def get_instances(filter_dict=None, org_id=None, page=1):
    """Get paginated list of instances with optional filtering."""
    base_query = _base_query()

    if org_id:
        base_query = base_query.filter(Product.organisation_id == org_id)

    if filter_dict:
        if 'name' in filter_dict.keys():
            base_query = base_query.filter(Instance.name.like("%%%s%%" % filter_dict['name']))
        if 'product' in filter_dict.keys():
            base_query = base_query.filter(Product.public_id == filter_dict['product'])

    base_query = base_query.paginate(page=page, per_page=10, error_out=False)
    pages = base_query.pages
    instances = base_query.items
    total = base_query.total

    instances = Serializer(instances, Instance, as_list=True).serialize()
    return instances, pages, total


def get_by_id(iid):
    """Get instance by public_id, serialized."""
    instance = _base_query().filter(Instance.public_id == iid).first()
    if instance:
        return Serializer(instance, Instance, as_list=False).serialize()
    return None


def get_by_id_orm(iid):
    """Get instance ORM object by public_id."""
    return Instance.query.filter_by(public_id=iid).filter(Instance.active == 1).first()


def update_instance(instance):
    """Commit instance updates to database."""
    db.session.commit()


def save_changes(data):
    """Add and commit new data to database."""
    db.session.add(data)
    db.session.commit()


def disable_by_id(iid):
    """Soft-delete an instance by public_id."""
    instance = Instance.query.filter_by(public_id=iid).filter_by(active=1).first()
    if instance:
        instance.active = 0
        db.session.commit()
        return GenerateResponse(code=200).generate()
    return GenerateResponse(code=404).generate()


def add_instance_to_group(group_id, instance_id, weight=0):
    """Add an instance to an instance group via the association table."""
    group = instance_group_services.get_by_id_orm(group_id)
    if not group:
        return GenerateResponse(code=404, message="Instance group not found").generate()

    instance = get_by_id_orm(instance_id)
    if not instance:
        return GenerateResponse(code=404, message="Instance not found").generate()

    exists = db.session.execute(
        instance_group_instance_associations.select().where(
            (instance_group_instance_associations.c.instance_group_id == group.id) &
            (instance_group_instance_associations.c.instance_id == instance.id)
        )
    ).first()
    if exists:
        return GenerateResponse(code=409).generate()

    db.session.execute(
        instance_group_instance_associations.insert().values(
            instance_group_id=group.id,
            instance_id=instance.id,
            weight=weight,
        )
    )
    db.session.commit()
    return GenerateResponse(code=201).generate()


def remove_instance_from_group(group_id, instance_id):
    """Remove an instance from an instance group via the association table."""
    group = instance_group_services.get_by_id_orm(group_id)
    if not group:
        return GenerateResponse(code=404, message="Instance group not found").generate()

    instance = get_by_id_orm(instance_id)
    if not instance:
        return GenerateResponse(code=404, message="Instance not found").generate()

    db.session.execute(
        instance_group_instance_associations.delete().where(
            (instance_group_instance_associations.c.instance_group_id == group.id) &
            (instance_group_instance_associations.c.instance_id == instance.id)
        )
    )
    db.session.commit()
    return GenerateResponse(code=200).generate()

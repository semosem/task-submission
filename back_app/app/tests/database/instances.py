import datetime

from app.main import db
from app.main.instance_operations.models.instance_group import InstanceGroup
from app.main.instance_operations.models.instance import Instance, instance_group_instance_associations


def create_instance_group(name, description, product_id, organization_id):
    """Create an instance group."""
    ig = InstanceGroup(
        name=name,
        description=description,
        product_id=product_id,
        organization_id=organization_id,
        date_created=datetime.datetime.now(),
    )
    db.session.add(ig)
    db.session.commit()
    return ig


def create_instance(name, description, product_id):
    """Create an instance."""
    instance = Instance(
        name=name,
        description=description,
        product_id=product_id,
        date_created=datetime.datetime.now(),
    )
    db.session.add(instance)
    db.session.commit()
    return instance


def add_instance_to_group(instance_group, instance, weight=0):
    """Add an instance to an instance group with a weight."""
    stmt = instance_group_instance_associations.insert().values(
        instance_group_id=instance_group.id,
        instance_id=instance.id,
        weight=weight,
    )
    db.session.execute(stmt)
    db.session.commit()

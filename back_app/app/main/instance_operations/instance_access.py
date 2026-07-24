from app.main.util.current_organization import get_current_org_id


def is_group_owner(gid):
    """Check if the current user's organization owns the instance group."""
    from app.main.instance_operations.services import instance_group_services
    org_id = get_current_org_id()
    group = instance_group_services.get_by_id_orm(gid)
    if group and group.organization_id == org_id:
        return True
    return False


def is_instance_owner(iid):
    """Check if the current user's organization owns the instance (via its product)."""
    from app.main.instance_operations.services import instance_services
    from app.main.product_operations.services import product_services
    org_id = get_current_org_id()
    instance = instance_services.get_by_id_orm(iid)
    if not instance:
        return False
    product = product_services.get_product(id=instance.product_id, orm=True, joined=False, internal=True)
    if product and product.organisation_id == org_id:
        return True
    return False

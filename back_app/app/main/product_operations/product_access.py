from app.main.product_operations.services import product_services
from app.main.util.current_organization import get_current_org_id


def is_owner(pid):
    """Check if the current user's organization owns the product."""
    org_id = get_current_org_id()
    product = product_services.get_product(id=pid, orm=True, joined=False)
    if product and product.organisation_id == org_id:
        return True
    return False

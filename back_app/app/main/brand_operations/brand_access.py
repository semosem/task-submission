from app.main.brand_operations import brand_services
from app.main.util.current_organization import get_current_org_id


def is_owner(pid):
    """Check if the current user's organization owns the brand."""
    org_id = get_current_org_id()
    brand = brand_services.get_by_id_orm(pid)
    if brand and brand.organization_id == org_id:
        return True
    return False

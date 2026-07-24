import datetime

from app.main import db
from app.main.brand_operations.brand import Brand


def create_brands_for_org(brand_dicts, org):
    """Create brands for an organization.
    :param brand_dicts: list of dicts with keys: name, description
    :param org: Organization ORM object
    :return: list of Brand ORM objects
    """
    brands = []
    for brand_dict in brand_dicts:
        brand = Brand(
            name=brand_dict['name'],
            description=brand_dict['description'],
            organization_id=org.id,
            date_created=datetime.datetime.now(),
        )
        db.session.add(brand)
        brands.append(brand)
    db.session.commit()
    return brands

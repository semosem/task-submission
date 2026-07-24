import datetime

from app.main import db
from app.main.product_operations.models.product import Product


def create_products_for_brand(product_dicts, brand, org):
    """Create products for a brand.
    :param product_dicts: list of dicts with keys: name, description
    :param brand: Brand ORM object
    :param org: Organization ORM object
    :return: list of Product ORM objects
    """
    products = []
    for product_dict in product_dicts:
        product = Product(
            name=product_dict['name'],
            description=product_dict['description'],
            organisation_id=org.id,
            brand_id=brand.id,
            date_created=datetime.datetime.now(),
        )
        db.session.add(product)
        products.append(product)
    db.session.commit()
    return products

import datetime
import logging

from flask_login import current_user

from app.main import db
from app.main.brand_operations import brand_services
from app.main.brand_operations.brand import Brand
from app.main.organization_operations import organization_services
from app.main.organization_operations.organization import Organization
from app.main.product_operations.models.product import Product
from app.main.util.orm_custom_serializer import Serializer
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)


def new_product(jsonData):
    """Create a new product."""
    brand = brand_services.get_by_id_orm(jsonData.get('brand_id'))
    if not brand:
        return GenerateResponse(code=400, message="Brand not found").generate()

    org_id = brand.organization_id

    # Non-admin users can only create products within their own organization
    if 'admin' not in current_user.roles:
        oid = organization_services.get_org(id=current_user.organization[0].id, orm=True, internal=True)
        if oid.id != org_id:
            return GenerateResponse(code=403).generate()

    new_pr = Product(
        name=jsonData.get('name'),
        description=jsonData.get('description'),
        organisation_id=org_id,
        brand_id=brand.id,
        date_created=datetime.datetime.now()
    )
    save_changes(new_pr)

    serialized = Serializer(new_pr, Product).serialize()
    return GenerateResponse(code=201, data=serialized).generate()


def get_product(id=None, orm=False, internal=False, joined=True, active=True, query=False):
    """Generic function to get products."""
    product_query = db.session
    if joined:
        product_query = product_query.query(Product, Brand, Organization).join(
            Brand, Product.brand_id == Brand.id).join(
            Organization, Organization.id == Product.organisation_id)
    else:
        product_query = product_query.query(Product)

    if active:
        product_query = product_query.filter(Product.active == 1)

    if id:
        if not internal:
            product_query = product_query.filter(Product.public_id == id)
        else:
            product_query = product_query.filter(Product.id == id)
        products = product_query.first()
    else:
        products = product_query.all()

    if query:
        return product_query

    if not orm:
        if not products:
            return None
        multi = not bool(id)
        serializer = Serializer(products, Product, as_list=multi).serialize()
        return serializer
    else:
        return products


def filter_product(filter_dict=None, org_id=None, page=1):
    """Get paginated list of products with optional filtering."""
    base_query = get_product(query=True)

    if org_id:
        base_query = base_query.filter(Organization.id == org_id)

    if filter_dict:
        if 'name' in filter_dict.keys():
            base_query = base_query.filter(Product.name.like("%%%s%%" % filter_dict['name']))
        if 'brand' in filter_dict.keys():
            base_query = base_query.filter(Brand.public_id == filter_dict['brand'])
        if 'organization' in filter_dict.keys():
            base_query = base_query.filter(Organization.public_id == filter_dict['organization'])

    base_query = base_query.paginate(page=page, per_page=10, error_out=False)
    pages = base_query.pages
    products = base_query.items
    total = base_query.total

    products = Serializer(products, Product, as_list=True).serialize()
    return products, pages, total


def update_product(product):
    """Commit product updates to database."""
    db.session.commit()


def save_changes(data):
    """Add and commit new data to database."""
    db.session.add(data)
    db.session.commit()


def disable_by_parent(ids):
    """Disable products by parent brand ids."""
    Product.query.filter(Product.brand_id.in_(ids)).filter_by(active=1).update(
        {Product.active: 0}, synchronize_session='fetch')
    db.session.commit()


def disable_by_id(pid):
    """Soft-delete a product by public_id."""
    product = Product.query.filter_by(public_id=pid).filter_by(active=1).first()
    if product:
        product.active = 0
        db.session.commit()
        return GenerateResponse(code=200).generate()
    return GenerateResponse(code=404).generate()


def get_by_id_orm(pid):
    """Get product ORM object by public_id."""
    return Product.query.filter_by(public_id=pid).filter(Product.active == 1).first()

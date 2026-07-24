import logging

from flask import request
from flask_restx import Resource
from flask_login import current_user
from app.main.util.decorator import roles_accepted

from app.main.product_operations.services import product_services
from app.main.product_operations.product_access import is_owner
from app.main.util.current_organization import get_current_org_id
from app.main.util.decorator import login_roles_allowed
from app.main.product_operations.dto import ProductDto
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)

api = ProductDto.api
api_search = ProductDto.filter
_product = ProductDto.product

parser = api.parser()


@api.route('/')
class ProductControllerIndex(Resource):
    """Product related endpoints"""

    @roles_accepted('admin', 'organization_admin', 'product_write')
    @api.response(200, 'Product created')
    @api.doc('Adding a new product')
    @api.expect(_product, validate=True)
    def post(self):
        data = request.json
        return product_services.new_product(data)


@api.route('/<product_id>')
class ProductControllerOperations(Resource):
    """Product related endpoints"""

    @roles_accepted('admin', 'organization_read_only', 'product_read')
    @api.doc('Get a product by ID')
    def get(self, product_id):
        product = product_services.get_product(id=product_id)
        if not product:
            return GenerateResponse(code=404).generate()
        if current_user.has_role('organization_read_only') or current_user.has_role('product_read'):
            if not is_owner(product_id):
                return GenerateResponse(code=403).generate()
        return GenerateResponse(code=200, data=product).generate()

    @roles_accepted('admin', 'organization_admin', 'product_write')
    @api.doc('Edit a product by ID')
    @api.expect(_product, validate=True)
    def put(self, product_id):
        data = request.json
        product = product_services.get_product(id=product_id, orm=True, joined=False)
        if product:
            if current_user.has_role('organization_admin'):
                if not is_owner(product_id):
                    return GenerateResponse(code=403).generate()
            product.name = data.get('name')
            product.description = data.get('description')
            product_services.update_product(product)
            return GenerateResponse(code=200).generate()
        return GenerateResponse(code=404).generate()

    @roles_accepted('admin', 'organization_admin', 'product_write')
    @api.doc('Delete a product by ID')
    def delete(self, product_id):
        if current_user.has_role('organization_admin'):
            if not is_owner(product_id):
                return GenerateResponse(code=403).generate()
        return product_services.disable_by_id(product_id)


@api.route('/search/<page>')
class ProductFilterController(Resource):
    """Get paginated list of products with filtering."""

    @api.expect(api_search)
    @login_roles_allowed('admin', 'organization_read_only', 'product_read')
    def post(self, page):
        data = request.json
        filter_dict = data.get('filter', {})
        current_org_id = None

        if current_user.has_role('organization_read_only') or current_user.has_role('product_read'):
            current_org_id = get_current_org_id()

        products, pages, total = product_services.filter_product(
            filter_dict=filter_dict, org_id=current_org_id, page=int(page)
        )
        return GenerateResponse(code=200, data=products, page=page, total_pages=pages, total_entries=total).generate()

import logging

from flask import request
from flask_restx import Resource, Namespace, fields
from flask_login import current_user
from app.main.util.decorator import roles_accepted

from app.main.brand_operations import brand_services
from app.main.brand_operations.brand_access import is_owner
from app.main.util.current_organization import get_current_org_id, user_can_access_all_orgs
from app.main.util.decorator import login_roles_allowed
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)

api = Namespace('brand', description='Brand related operations')
_brand = api.model('brand', {
    'name': fields.String(required=True, description='Name of the brand'),
    'description': fields.String(required=False, description='Description of the brand'),
    'organization_id': fields.String(required=False, description='Organization this brand belongs to'),
})
_brand_filter = api.model('brand_filter', {
    'filter': fields.Nested(api.model('filter_brand', {
        'name': fields.String(required=False, description='Filter by brand name'),
        'organization': fields.String(required=False, description='Filter by organization public_id'),
    }))
})

parser = api.parser()


@api.route('/')
class BrandControllerIndex(Resource):
    """Brand related endpoints"""

    @roles_accepted('admin', 'organization_admin', 'brand_write')
    @api.response(201, 'Brand created')
    @api.response(400, 'Invalid payload')
    @api.response(403, 'Insufficient permissions')
    @api.doc('Adding a new brand')
    @api.expect(_brand, validate=True)
    def post(self):
        data = request.json
        return brand_services.new_brand(data)

    @roles_accepted('admin', 'organization_read_only', 'brand_read')
    @api.doc('Get all brands')
    def get(self):
        if current_user.has_role('organization_read_only') or current_user.has_role('brand_read'):
            org_id = get_current_org_id()
            brand = brand_services.get_all_brand(org_id=org_id)
            return GenerateResponse(code=200, data=brand).generate()
        else:
            brand = brand_services.get_all_brand()
            return GenerateResponse(code=200, data=brand).generate()


@api.route('/<brand_id>')
class BrandControllerOperations(Resource):
    """Brand related endpoints"""

    @roles_accepted('admin', 'organization_read_only', 'brand_read')
    @api.doc('Get brand by ID')
    def get(self, brand_id):
        """Get brand by public ID"""
        brand = brand_services.get_by_id(brand_id)
        if brand:
            if current_user.has_role('organization_read_only') or current_user.has_role('brand_read'):
                if not is_owner(brand_id):
                    return GenerateResponse(code=403).generate()
            return GenerateResponse(code=200, data=brand).generate()
        return GenerateResponse(code=404).generate()

    @roles_accepted('admin', 'organization_admin', 'brand_write')
    @api.doc('Edit a brand by ID')
    @api.response(200, 'Brand edited successfully')
    @api.response(400, 'Invalid payload')
    @api.response(403, 'Insufficient permissions')
    @api.expect(_brand, validate=True)
    def put(self, brand_id):
        """Edit brand by public ID"""
        data = request.json
        brand = brand_services.get_by_id_orm(brand_id)
        if brand:
            if current_user.has_role('organization_admin'):
                if not is_owner(brand_id):
                    return GenerateResponse(code=403).generate()

            brand.name = data.get('name')
            brand.description = data.get('description')
            brand_services.update_brand(brand)
            return GenerateResponse(code=200).generate()

        return GenerateResponse(code=403).generate()

    @roles_accepted('admin', 'organization_admin', 'brand_write')
    @api.doc('Delete a brand by ID')
    @api.response(200, 'Brand and related resources deleted successfully')
    @api.response(400, 'Invalid payload')
    @api.response(403, 'Insufficient permissions')
    def delete(self, brand_id):
        brand = brand_services.get_by_id_orm(brand_id)
        if brand:
            if current_user.has_role('organization_admin'):
                if not is_owner(brand_id):
                    return GenerateResponse(code=403).generate()
        return brand_services.disable_by_id(brand_id)


@api.route('/search/<page>')
class FilterBrandController(Resource):

    @login_roles_allowed('admin', 'organization_read_only', 'brand_read')
    @api.doc('Search brands')
    @api.expect(_brand_filter)
    def post(self, page):
        data = request.json
        organization_id = None

        if user_can_access_all_orgs() is not True:
            organization_id = get_current_org_id()

        filter_dict = data.get('filter', {})
        brands, pages, total = brand_services.get_brands(filter_dict=filter_dict, org_id=organization_id, page=int(page))
        return GenerateResponse(code=200, data=brands, total_pages=pages, total_entries=total).generate()

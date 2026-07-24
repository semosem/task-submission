import logging

from flask import request
from flask_restx import Resource, Namespace, fields
from flask_login import current_user

from app.main.instance_operations.instance_access import is_group_owner
from app.main.instance_operations.services import instance_group_services
from app.main.util.current_organization import get_current_org_id, user_can_access_all_orgs
from app.main.util.decorator import roles_accepted, login_roles_allowed
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)

api = Namespace('instance_group', description='Instance group related operations')
_instance_group = api.model('instance_group', {
    'name': fields.String(required=True, description='Name of the instance group'),
    'description': fields.String(required=False, description='Description of the instance group'),
    'product_id': fields.String(required=False, description='Product this instance group belongs to'),
})
_instance_group_filter = api.model('instance_group_filter', {
    'filter': fields.Nested(api.model('filter_instance_group', {
        'name': fields.String(required=False, description='Filter by name'),
        'product': fields.String(required=False, description='Filter by product public_id'),
        'organization': fields.String(required=False, description='Filter by organization public_id'),
    }))
})


@api.route('/')
class InstanceGroupIndex(Resource):
    """Instance group collection endpoints"""

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.response(201, 'Instance group created')
    @api.response(400, 'Invalid payload')
    @api.response(403, 'Insufficient permissions')
    @api.doc('Create a new instance group')
    @api.expect(_instance_group, validate=True)
    def post(self):
        data = request.json
        return instance_group_services.new_instance_group(data)


@api.route('/<group_id>')
class InstanceGroupOperations(Resource):
    """Instance group item endpoints"""

    @roles_accepted('admin', 'organization_read_only', 'instance_read')
    @api.doc('Get an instance group by ID')
    def get(self, group_id):
        group = instance_group_services.get_by_id(group_id)
        if group:
            if current_user.has_role('organization_read_only') or current_user.has_role('instance_read'):
                if not is_group_owner(group_id):
                    return GenerateResponse(code=403).generate()
            return GenerateResponse(code=200, data=group).generate()
        return GenerateResponse(code=404).generate()

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.doc('Edit an instance group by ID')
    @api.response(200, 'Instance group edited successfully')
    @api.response(403, 'Insufficient permissions')
    @api.expect(_instance_group, validate=True)
    def put(self, group_id):
        data = request.json
        group = instance_group_services.get_by_id_orm(group_id)
        if group:
            if current_user.has_role('organization_admin'):
                if not is_group_owner(group_id):
                    return GenerateResponse(code=403).generate()
            group.name = data.get('name')
            group.description = data.get('description')
            instance_group_services.update_instance_group(group)
            return GenerateResponse(code=200).generate()
        return GenerateResponse(code=404).generate()

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.doc('Delete an instance group by ID')
    @api.response(200, 'Instance group deleted successfully')
    @api.response(403, 'Insufficient permissions')
    def delete(self, group_id):
        group = instance_group_services.get_by_id_orm(group_id)
        if group:
            if current_user.has_role('organization_admin'):
                if not is_group_owner(group_id):
                    return GenerateResponse(code=403).generate()
        return instance_group_services.disable_by_id(group_id)


@api.route('/search/<page>')
class InstanceGroupSearch(Resource):
    """Search instance groups"""

    @login_roles_allowed('admin', 'organization_read_only', 'instance_read')
    @api.doc('Search instance groups')
    @api.expect(_instance_group_filter)
    def post(self, page):
        data = request.json
        organization_id = None

        if user_can_access_all_orgs() is not True:
            organization_id = get_current_org_id()

        filter_dict = data.get('filter', {})
        groups, pages, total = instance_group_services.get_instance_groups(
            filter_dict=filter_dict, org_id=organization_id, page=int(page)
        )
        return GenerateResponse(code=200, data=groups, total_pages=pages, total_entries=total).generate()

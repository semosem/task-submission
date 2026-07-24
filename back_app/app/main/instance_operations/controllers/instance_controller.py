import logging

from flask import request
from flask_restx import Resource, Namespace, fields
from flask_login import current_user

from app.main.instance_operations.instance_access import is_instance_owner, is_group_owner
from app.main.instance_operations.services import instance_services
from app.main.util.current_organization import get_current_org_id, user_can_access_all_orgs
from app.main.util.decorator import roles_accepted, login_roles_allowed
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)

api = Namespace('instance', description='Instance related operations')
_instance = api.model('instance', {
    'name': fields.String(required=True, description='Name of the instance'),
    'description': fields.String(required=False, description='Description of the instance'),
    'product_id': fields.String(required=False, description='Product this instance belongs to'),
})
_instance_filter = api.model('instance_filter', {
    'filter': fields.Nested(api.model('filter_instance', {
        'name': fields.String(required=False, description='Filter by name'),
        'product': fields.String(required=False, description='Filter by product public_id'),
    }))
})
_instance_group_link = api.model('instance_group_link', {
    'weight': fields.Integer(required=False, description='Ordering weight within the group'),
})


@api.route('/')
class InstanceIndex(Resource):
    """Instance collection endpoints"""

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.response(201, 'Instance created')
    @api.response(400, 'Invalid payload')
    @api.response(403, 'Insufficient permissions')
    @api.doc('Create a new instance')
    @api.expect(_instance, validate=True)
    def post(self):
        data = request.json
        return instance_services.new_instance(data)


@api.route('/<instance_id>')
class InstanceOperations(Resource):
    """Instance item endpoints"""

    @roles_accepted('admin', 'organization_read_only', 'instance_read')
    @api.doc('Get an instance by ID')
    def get(self, instance_id):
        instance = instance_services.get_by_id(instance_id)
        if instance:
            if current_user.has_role('organization_read_only') or current_user.has_role('instance_read'):
                if not is_instance_owner(instance_id):
                    return GenerateResponse(code=403).generate()
            return GenerateResponse(code=200, data=instance).generate()
        return GenerateResponse(code=404).generate()

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.doc('Edit an instance by ID')
    @api.response(200, 'Instance edited successfully')
    @api.response(403, 'Insufficient permissions')
    @api.expect(_instance, validate=True)
    def put(self, instance_id):
        data = request.json
        instance = instance_services.get_by_id_orm(instance_id)
        if instance:
            if current_user.has_role('organization_admin'):
                if not is_instance_owner(instance_id):
                    return GenerateResponse(code=403).generate()
            instance.name = data.get('name')
            instance.description = data.get('description')
            instance_services.update_instance(instance)
            return GenerateResponse(code=200).generate()
        return GenerateResponse(code=404).generate()

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.doc('Delete an instance by ID')
    @api.response(200, 'Instance deleted successfully')
    @api.response(403, 'Insufficient permissions')
    def delete(self, instance_id):
        instance = instance_services.get_by_id_orm(instance_id)
        if instance:
            if current_user.has_role('organization_admin'):
                if not is_instance_owner(instance_id):
                    return GenerateResponse(code=403).generate()
        return instance_services.disable_by_id(instance_id)


@api.route('/search/<page>')
class InstanceSearch(Resource):
    """Search instances"""

    @login_roles_allowed('admin', 'organization_read_only', 'instance_read')
    @api.doc('Search instances')
    @api.expect(_instance_filter)
    def post(self, page):
        data = request.json
        organization_id = None

        if user_can_access_all_orgs() is not True:
            organization_id = get_current_org_id()

        filter_dict = data.get('filter', {})
        instances, pages, total = instance_services.get_instances(
            filter_dict=filter_dict, org_id=organization_id, page=int(page)
        )
        return GenerateResponse(code=200, data=instances, total_pages=pages, total_entries=total).generate()


@api.route('/<instance_id>/group/<group_id>')
class InstanceGroupMembership(Resource):
    """Manage membership of an instance within an instance group"""

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.doc('Add an instance to an instance group')
    @api.response(201, 'Instance added to group')
    @api.response(403, 'Insufficient permissions')
    @api.response(404, 'Instance or group not found')
    @api.response(409, 'Instance already in group')
    @api.expect(_instance_group_link)
    def post(self, instance_id, group_id):
        if current_user.has_role('organization_admin'):
            if not is_instance_owner(instance_id) or not is_group_owner(group_id):
                return GenerateResponse(code=403).generate()
        data = request.json or {}
        weight = data.get('weight', 0)
        return instance_services.add_instance_to_group(group_id, instance_id, weight=weight)

    @roles_accepted('admin', 'organization_admin', 'instance_write')
    @api.doc('Remove an instance from an instance group')
    @api.response(200, 'Instance removed from group')
    @api.response(403, 'Insufficient permissions')
    @api.response(404, 'Instance or group not found')
    def delete(self, instance_id, group_id):
        if current_user.has_role('organization_admin'):
            if not is_instance_owner(instance_id) or not is_group_owner(group_id):
                return GenerateResponse(code=403).generate()
        return instance_services.remove_instance_from_group(group_id, instance_id)

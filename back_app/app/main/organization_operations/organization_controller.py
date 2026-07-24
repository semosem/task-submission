import logging

from flask import request
from flask_restx import Resource, Namespace, fields
from flask_login import current_user
from app.main.util.decorator import roles_accepted

from app.main.organization_operations import organization_services
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)

api = Namespace('organization', description='Organization related operations')
_organization = api.model('organization', {
    'name': fields.String(required=True, description='Name of the organization'),
    'description': fields.String(required=False, description='Description of the organization'),
    'email': fields.String(required=False, description='Contact email'),
})


@api.route('/')
class OrganizationList(Resource):
    @roles_accepted('admin')
    @api.doc('Get all organizations')
    def get(self):
        from app.main.organization_operations.organization import Organization
        from app.main import db
        orgs = Organization.query.filter(Organization.active == 1).all()
        from app.main.util.orm_custom_serializer import Serializer
        serialized = Serializer(orgs, Organization, as_list=True).serialize() if orgs else []
        return GenerateResponse(code=200, data=serialized).generate()


@api.route('/<org_id>')
class OrganizationOperations(Resource):
    @roles_accepted('admin', 'organization_admin', 'organization_read_only')
    @api.doc('Get organization by ID')
    def get(self, org_id):
        org = organization_services.get_org(id=org_id)
        if org:
            return GenerateResponse(code=200, data=org).generate()
        return GenerateResponse(code=404).generate()

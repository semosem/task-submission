import logging

from flask import request, abort
from flask_restx import Resource, Namespace, fields
from flask_login import current_user, login_user, logout_user
from werkzeug.security import check_password_hash

from app.main.user_operations.user import User
from app.main.util.response_generator import GenerateResponse

log = logging.getLogger(__name__)

api = Namespace('auth', description='Authentication related operations')
_auth = api.model('auth_details', {
    'email': fields.String(required=True, description='The email address'),
    'password': fields.String(required=True, description='The user password'),
})


@api.route('/check-loggedin')
class CheckLoggedIn(Resource):
    @api.doc('Check if user is logged in')
    def get(self):
        """Check if user is logged in"""
        if current_user.is_authenticated:
            roles = [role.name for role in current_user.roles] if len(current_user.roles) > 0 else None
            response_object = {
                'authenticated': True,
                'user': {
                    'id': current_user.public_id,
                    'role': roles,
                    'name': current_user.first_name,
                    'first_name': current_user.first_name,
                    'last_name': current_user.last_name,
                    'organization_id': current_user.organization[0].public_id if current_user.organization else None,
                    'organization_name': current_user.organization[0].name if current_user.organization else None,
                }
            }
        else:
            response_object = {
                'authenticated': False,
            }
        return GenerateResponse(code=200, data=response_object).generate()


@api.route('/logout')
class UserLogout(Resource):
    @api.doc('logout user')
    def get(self):
        """Logout user"""
        logout_user()
        return GenerateResponse(code=200).generate()


@api.route('/login')
class UserLogin(Resource):
    @api.doc('login user')
    @api.expect(_auth)
    @api.response(200, 'Successfully authenticated.')
    def post(self):
        """Login user"""
        data = request.json
        if not data:
            abort(400)

        user = User.query.filter_by(email=data.get('email')).first()
        if user is None:
            return GenerateResponse(code=400, message='Bad request, please check your input').generate()

        if not check_password_hash(user.password, data.get('password')):
            return GenerateResponse(code=400, message='Bad request, please check your input').generate()

        login_user(user)
        roles = [role.name for role in user.roles] if len(user.roles) > 0 else None
        try:
            org = user.organization[0] if user.organization else None
        except (IndexError, AttributeError):
            org = None

        response = {
            'user': {
                'id': user.public_id,
                'role': roles,
                'name': user.first_name,
                'authentication_token': user.public_id,
                'organization_id': org.public_id if org else None,
                'organization_name': org.name if org else None,
            }
        }
        return GenerateResponse(code=200, data=response).generate()

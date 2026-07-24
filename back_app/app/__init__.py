from flask import Blueprint
from flask_restx import Api

from app.main.system_operations.system_controller import api as system_ns
from app.main.user_operations.auth_controller import api as auth_ns
from app.main.organization_operations.organization_controller import api as organization_ns
from app.main.brand_operations.brand_controller import api as brand_ns
from app.main.product_operations.controllers.product_controller import api as product_ns
from app.main.instance_operations.controllers.instance_group_controller import api as instance_group_ns
from app.main.instance_operations.controllers.instance_controller import api as instance_ns

blueprint = Blueprint('api', __name__, url_prefix='/v1.0')

authorizations = {
    'cookieAuth': {
        'type': 'apiKey',
        'in': 'cookie',
        'name': 'session'
    },
}

api = Api(
    blueprint,
    title='TrueMed Interview API',
    version='1.0',
    description='TrueMed Interview Coding Exam API. Use this API to complete the exam tasks.',
    authorizations=authorizations,
    doc='/docs/',
)

api.add_namespace(system_ns, path='/system')
api.add_namespace(auth_ns, path='/auth')
api.add_namespace(organization_ns)
api.add_namespace(brand_ns)
api.add_namespace(product_ns)
api.add_namespace(instance_group_ns)
api.add_namespace(instance_ns)

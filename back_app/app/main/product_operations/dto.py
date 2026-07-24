from flask_restx import Namespace, fields


class ProductDto:
    api = Namespace('product', 'Used for all operations related to products.')
    product = api.model('product', {
        'public_id': fields.String(required=False, description='id of the product'),
        'name': fields.String(required=True, description='name of the product'),
        'description': fields.String(required=True, description='short summary of the product'),
        'brand_id': fields.String(required=False, description='brand this product belongs to'),
    })
    filter = api.model('product_filter', {
        "filter": fields.Nested(api.model('filter_product', {
            "name": fields.String(required=False, description="Name of product"),
            "brand": fields.String(required=False, description="Brand public_id"),
            "organization": fields.String(required=False, description="Organization public_id"),
        }))
    })

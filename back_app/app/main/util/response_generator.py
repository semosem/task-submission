import json

from flask import make_response, jsonify
import logging
log = logging.getLogger(__name__)


class GenerateResponse:
    def __init__(self, code, message=None, data=None, meta=None, page=None, total_pages=None, total_entries=None,
                 resource_limit=None, action=None):
        self.code = code
        self.message = message
        self.data = data
        self.meta = meta
        self.page = page
        self.total_pages = total_pages
        self.total_entries = total_entries
        self.resource_limit = resource_limit
        self.action = action

    @staticmethod
    def not_found():
        response_object = {
            'success': False,
            'message': "The requested URL was not found on the server. If you entered the URL "
                       "manually please check your spelling and try again."
        }
        response = jsonify(response_object)
        response.status_code = 404
        return response

    def unauthorized(self):
        response_object = {
            'success': False,
            'message': self.message if self.message is not None else "Not allowed"
        }
        response = jsonify(response_object)
        response.status_code = 403
        return response

    def created(self):
        response_object = {
            'success': True,
            'message': "Resource successfully created",
        }
        if self.data:
            response_object['data'] = self.data
        response = jsonify(response_object)
        response.status_code = 201
        return response

    def no_content(self):
        response_object = {
            'success': True,
            'message': self.message if self.message is not None else "No content was found",
        }
        response = jsonify(response_object)
        response.status_code = 204
        return response

    def bad_request(self):
        response_object = {
            'success': False,
            'message': self.message if self.message is not None else "Bad request, please check your input"
        }
        response = jsonify(response_object)
        response.status_code = 400
        return response

    def success(self):
        response_object = {
            'success': True,
            'data': self.data
        }

        response_object['meta'] = {
            "page": self.page,
            "total_pages": self.total_pages,
            "total_entries": self.total_entries,
            "resource_limit": self.resource_limit
        }
        if self.meta:
            for key, value in self.meta.items():
                response_object['meta'][key] = value
        response = jsonify(response_object)
        response.status_code = 200
        return response

    @staticmethod
    def conflict():
        response_object = {
            'success': False,
            'message': "resource already exists"
        }
        response = jsonify(response_object)
        response.status_code = 409
        return response

    @staticmethod
    def gone():
        response_object = {
            'success': False,
            'message': "Resource removed"
        }
        response = jsonify(response_object)
        response.status_code = 410
        return response

    @staticmethod
    def error():
        response_object = {
            'success': False,
            'message': "An internal server error occurred"
        }
        response = jsonify(response_object)
        response.status_code = 500
        return response

    def generate(self):
        if self.action is not None:
            return self.after_action()
        elif self.code == 200:
            return self.success()
        elif self.code == 201:
            return self.created()
        elif self.code == 204:
            return self.no_content()
        elif self.code == 404:
            return self.not_found()
        elif self.code == 400:
            return self.bad_request()
        elif self.code == 409:
            return self.conflict()
        elif self.code == 403:
            return self.unauthorized()
        elif self.code == 410:
            return self.gone()
        elif self.code == 500:
            return self.error()

    def after_action(self):
        response_object = {
            'success': False,
            'message': self.message if self.message is not None else "Redirecting to the requested resource",
            'action': self.action if self.action is not None else "redirect"
        }
        response = jsonify(response_object)
        response.status_code = self.code if self.code else 302
        return response

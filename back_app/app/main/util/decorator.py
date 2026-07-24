import logging
from functools import wraps

from flask import request
from flask_login import current_user

log = logging.getLogger(__name__)


RESPONSE_NOT_AUTHORIZED = {
    'status': 'fail',
    'message': 'Not authorized to perform this action'
}


def check_roles_from_user(roles):
    """
    Check if the current user has one of the required roles
        :param roles: list of str
        :return: bool
    """
    for role in roles:
        if current_user.has_role(role):
            return True
    return False


def login_roles_allowed(*roles: str):
    """Decorator that checks if the logged-in user has one of the required roles."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if not current_user.is_authenticated:
                return RESPONSE_NOT_AUTHORIZED, 403

            roles_array = list(roles)
            user_check = check_roles_from_user(roles=roles_array)
            if user_check is not True:
                return RESPONSE_NOT_AUTHORIZED, 403
            return f(*args, **kwargs)

        return decorated
    return decorator


# Alias matching Flask-Security's decorator name for familiarity
roles_accepted = login_roles_allowed

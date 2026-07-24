from flask_login import current_user


def get_current_org_id(pub=False):
    """
    Get current user's organization id.
    :param pub: bool - if True, returns the public_id instead of internal id
    :return: int or str or None
    """
    try:
        if not current_user.is_authenticated:
            return None

        if current_user.organization is None or len(current_user.organization) == 0:
            return None

        if pub:
            return current_user.organization[0].public_id
        else:
            return current_user.organization[0].id
    except Exception:
        return None


def user_can_access_all_orgs():
    """
    Check if the current user can access all organizations (is admin).
    :return: bool
    """
    try:
        return current_user.has_role('admin') or current_user.has_role('access_all_organizations')
    except Exception:
        return False

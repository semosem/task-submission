from app.main.user_operations.user_service import create_user


def create_users(truemed_org, customer_org_1, customer_org_2):
    """Create test users for each organization."""
    truemed_admin = create_user(
        email="hemmo.latvala@truemedinc.com",
        first_name="Hemmo",
        last_name="Latvala",
        password="password",
        roles_list=['admin'],
        organization=truemed_org,
    )

    customer_org_1_admin = create_user(
        email="customer.admin@truemedinc.com",
        first_name="Customer",
        last_name="Admin",
        password="password",
        roles_list=['organization_admin', 'brand_write', 'brand_read', 'product_write', 'product_read', 'instance_write', 'instance_read', 'scan_write', 'scan_read'],
        organization=customer_org_1,
    )

    customer_org_1_read_only = create_user(
        email="customer.readonly@truemedinc.com",
        first_name="Customer",
        last_name="ReadOnly",
        password="password",
        roles_list=['organization_read_only', 'brand_read', 'product_read', 'instance_read', 'scan_read'],
        organization=customer_org_1,
    )

    customer_org_2_admin = create_user(
        email="customer2.admin@truemedinc.com",
        first_name="Customer2",
        last_name="Admin",
        password="password",
        roles_list=['organization_admin', 'brand_write', 'brand_read', 'product_write', 'product_read', 'instance_write', 'instance_read', 'scan_write', 'scan_read'],
        organization=customer_org_2,
    )

    customer_org_2_read_only = create_user(
        email="customer2.readonly@truemedinc.com",
        first_name="Customer2",
        last_name="ReadOnly",
        password="password",
        roles_list=['organization_read_only', 'brand_read', 'product_read', 'instance_read', 'scan_read'],
        organization=customer_org_2,
    )

    return truemed_admin, customer_org_1_admin, customer_org_1_read_only, customer_org_2_admin, customer_org_2_read_only

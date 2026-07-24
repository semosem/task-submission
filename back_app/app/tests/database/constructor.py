"""
This module contains the database setup for testing.
"""

from app.main import db
from app.tests.database.organizations import create_organizations
from app.tests.database.users import create_users
from app.tests.database.brands import create_brands_for_org
from app.tests.database.products import create_products_for_brand
from app.tests.database.instances import create_instance_group, create_instance, add_instance_to_group
from app.tests.database.scan_groups import create_scan_group, create_scan_result
from app.main.user_operations.user_service import first_user, find_or_create_roles


def create_test_data():
    """Create test data for the tests."""

    # Fundamental data
    find_or_create_roles()
    first_user("password")

    # Create test organizations
    truemed_org, customer_org_1, customer_org_2 = create_organizations()

    # User creation
    (
        truemed_admin_user,
        customer_org_1_admin_user,
        customer_org_1_read_only_user,
        customer_org_2_admin_user,
        customer_org_2_read_only_user,
    ) = create_users(truemed_org, customer_org_1, customer_org_2)

    # Brand creation — TrueMed org
    tm_brands = [
        {"name": "Benzatinor", "description": "This is a test brand"},
        {"name": "Benzator", "description": "This is a test brand"},
    ]
    tm_brand_1, tm_brand_2 = create_brands_for_org(tm_brands, truemed_org)

    # Brand creation — Customer org 1
    customer_org_1_brands = [
        {"name": "Branderol", "description": "This is a test brand"},
        {"name": "Brandoni", "description": "This is a test brand"},
    ]
    customer_org_1_brand_1, customer_org_1_brand_2 = create_brands_for_org(customer_org_1_brands, customer_org_1)

    # Brand creation — Customer org 2
    customer_org_2_brands = [
        {"name": "Brank", "description": "This is a test brand"},
        {"name": "Brando", "description": "This is a test brand"},
    ]
    customer_org_2_brand_1, customer_org_2_brand_2 = create_brands_for_org(customer_org_2_brands, customer_org_2)

    # Product creation — TrueMed brands
    tm_products_1 = [
        {"name": "Benzatinor 150mg", "description": "This is a test product"},
        {"name": "Benzatinor 300mg", "description": "This is a test product"},
    ]
    tm_brand_1_products = create_products_for_brand(tm_products_1, tm_brand_1, truemed_org)

    tm_products_2 = [
        {"name": "Benzator 4mL", "description": "This is a test product"},
        {"name": "Benzator 8mL", "description": "This is a test product"},
    ]
    tm_brand_2_products = create_products_for_brand(tm_products_2, tm_brand_2, truemed_org)

    # Product creation — Customer org 1 brands
    c1_products_1 = [
        {"name": "Branderol 150mg", "description": "This is a test product"},
        {"name": "Branderol 300mg", "description": "This is a test product"},
    ]
    c1_brand_1_products = create_products_for_brand(c1_products_1, customer_org_1_brand_1, customer_org_1)

    c1_products_2 = [
        {"name": "Brandoni 4mL", "description": "This is a test product"},
        {"name": "Brandoni 8mL", "description": "This is a test product"},
    ]
    c1_brand_2_products = create_products_for_brand(c1_products_2, customer_org_1_brand_2, customer_org_1)

    # Product creation — Customer org 2 brands
    c2_products_1 = [
        {"name": "Brank 150mg", "description": "This is a test product"},
        {"name": "Brank 300mg", "description": "This is a test product"},
    ]
    c2_brand_1_products = create_products_for_brand(c2_products_1, customer_org_2_brand_1, customer_org_2)

    c2_products_2 = [
        {"name": "Brando 4mL", "description": "This is a test product"},
        {"name": "Brando 8mL", "description": "This is a test product"},
    ]
    c2_brand_2_products = create_products_for_brand(c2_products_2, customer_org_2_brand_2, customer_org_2)

    # Instance creation — one group with two instances for TrueMed
    instance_group = create_instance_group(
        name="Instance Group A",
        description="Test instance group A",
        product_id=tm_brand_1_products[0].id,
        organization_id=truemed_org.id,
    )

    instance_a = create_instance(
        name="Instance A",
        description="Test instance A",
        product_id=tm_brand_1_products[0].id,
    )
    instance_b = create_instance(
        name="Instance B",
        description="Test instance B",
        product_id=tm_brand_1_products[0].id,
    )

    add_instance_to_group(instance_group, instance_a, weight=0)
    add_instance_to_group(instance_group, instance_b, weight=1)

    # Scan group creation — two scan groups with results
    scan_group_1 = create_scan_group(
        instance_group_id=instance_group.id,
        organization_id=truemed_org.id,
        user_id=truemed_admin_user.id,
        case_identifier="Case A",
    )
    create_scan_result(
        scan_group_id=scan_group_1.id,
        instance_id=instance_a.id,
        product_id=tm_brand_1_products[0].id,
        score=0.95,
        result="pass",
    )

    scan_group_2 = create_scan_group(
        instance_group_id=instance_group.id,
        organization_id=truemed_org.id,
        user_id=truemed_admin_user.id,
        case_identifier="Case B",
    )
    create_scan_result(
        scan_group_id=scan_group_2.id,
        instance_id=instance_b.id,
        product_id=tm_brand_1_products[0].id,
        score=0.42,
        result="fail",
    )

    db.session.flush()
    db.session.commit()

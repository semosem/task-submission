import datetime

from app.main import db
from app.main.organization_operations.organization import Organization


def create_organizations():
    """Create test organizations."""
    truemed_org = Organization(
        name="TrueMed",
        description="TrueMed test organization",
        email="admin@truemedinc.com",
        date_created=datetime.datetime.now(),
    )
    db.session.add(truemed_org)

    customer_org_1 = Organization(
        name="Customer Org 1",
        description="First customer organization",
        email="admin@customer1.com",
        date_created=datetime.datetime.now(),
    )
    db.session.add(customer_org_1)

    customer_org_2 = Organization(
        name="Customer Org 2",
        description="Second customer organization",
        email="admin@customer2.com",
        date_created=datetime.datetime.now(),
    )
    db.session.add(customer_org_2)

    db.session.commit()
    return truemed_org, customer_org_1, customer_org_2

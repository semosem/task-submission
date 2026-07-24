import os
import uuid
import datetime
import unittest

from flask.cli import FlaskGroup

from app.main import app as flask_app, db
from app import blueprint
from app.main.user_operations.user_service import first_user, find_or_create_roles


def seed_demo_data():
    """Populate the database with realistic demo data."""
    from app.main.organization_operations.organization import Organization
    from app.main.brand_operations.brand import Brand
    from app.main.product_operations.models.product import Product
    from app.main.instance_operations.models.instance_group import InstanceGroup
    from app.main.instance_operations.models.instance import Instance, instance_group_instance_associations
    from app.main.scan_operations.models.scan_group import ScanGroup
    from app.main.scan_operations.models.scan_result import ScanResult

    now = datetime.datetime.now()

    # --- Organization ---
    org = Organization(
        name="Acme Pharmaceuticals",
        description="Demo pharmaceutical company",
        email="admin@acmepharma.com",
        date_created=now,
    )
    db.session.add(org)
    db.session.flush()

    # --- Brands ---
    brand_data = [
        ("Cardiolex", "Cardiovascular product line"),
        ("Neurovex", "Neurological product line"),
        ("Dermafine", "Dermatological product line"),
    ]
    brands = []
    for name, desc in brand_data:
        b = Brand(name=name, description=desc, organization_id=org.id, date_created=now)
        db.session.add(b)
        brands.append(b)
    db.session.flush()

    # --- Products (2 per brand) ---
    product_data = {
        0: [("Cardiolex 10mg Tablets", "10mg tablet formulation"),
            ("Cardiolex 25mg Capsules", "25mg capsule formulation")],
        1: [("Neurovex 50mg Injection", "50mg injectable solution"),
            ("Neurovex 100mg Oral Suspension", "100mg oral suspension")],
        2: [("Dermafine 0.5% Cream", "Topical cream 0.5%"),
            ("Dermafine 1% Ointment", "Topical ointment 1%")],
    }
    products = []
    for brand_idx, prods in product_data.items():
        for pname, pdesc in prods:
            p = Product(
                name=pname, description=pdesc,
                organisation_id=org.id, brand_id=brands[brand_idx].id,
                date_created=now,
            )
            db.session.add(p)
            products.append(p)
    db.session.flush()

    # --- Instance Groups & Instances (for first 3 products) ---
    admin_user = db.session.execute(
        db.select(db.Model.metadata.tables['user'].c.id).limit(1)
    ).scalar()

    instance_groups = []
    all_instances = []
    for i, product in enumerate(products[:3]):
        ig = InstanceGroup(
            name=f"{product.name} - Batch {i+1}",
            description=f"Instance group for {product.name}",
            product_id=product.id,
            organization_id=org.id,
            date_created=now,
        )
        db.session.add(ig)
        db.session.flush()
        instance_groups.append(ig)

        # 2 instances per group
        for j in range(2):
            inst = Instance(
                name=f"{product.name} Sample {chr(65+j)}",
                description=f"Sample {chr(65+j)} of {product.name}",
                product_id=product.id,
                date_created=now,
            )
            db.session.add(inst)
            db.session.flush()
            all_instances.append(inst)

            db.session.execute(
                instance_group_instance_associations.insert().values(
                    instance_group_id=ig.id,
                    instance_id=inst.id,
                    weight=j,
                )
            )

    db.session.flush()

    # --- Scan Groups & Results ---
    scores = [0.97, 0.88, 0.45, 0.92, 0.31, 0.76]
    results = ["pass", "pass", "fail", "pass", "fail", "pass"]

    for idx, ig in enumerate(instance_groups):
        sg = ScanGroup(
            instance_group_id=ig.id,
            organization_id=org.id,
            user_id=admin_user,
            case_identifier=f"CASE-{1001+idx}",
            date_created=now,
        )
        db.session.add(sg)
        db.session.flush()

        # 2 scan results per group (matching the 2 instances)
        for j in range(2):
            si = idx * 2 + j
            sr = ScanResult(
                ticket_number=f"TKT-{uuid.uuid4().hex[:8].upper()}",
                scan_group_id=sg.id,
                instance_id=all_instances[si].id,
                product_id=products[idx].id,
                score=scores[si],
                result=results[si],
                date_created=now,
            )
            db.session.add(sr)

    db.session.commit()
    print("Demo data seeded: 1 org, 3 brands, 6 products, 3 instance groups, 6 instances, 3 scan groups, 6 scan results.")


flask_app.register_blueprint(blueprint)
flask_app.app_context().push()

# Auto-create tables and seed data if the DB is empty
from sqlalchemy import inspect
# Import all models so db.create_all() knows about every table
import app.main.organization_operations.organization
import app.main.brand_operations.brand
import app.main.product_operations.models.product
import app.main.instance_operations.models.instance_group
import app.main.instance_operations.models.instance
import app.main.scan_operations.models.scan_group
import app.main.scan_operations.models.scan_result

inspector = inspect(db.engine)
if not inspector.has_table('user'):
    db.create_all()
    find_or_create_roles()
    first_user("password")
    seed_demo_data()
    print("Database auto-initialized with tables, roles, admin user, and demo data.")

cli = FlaskGroup(flask_app)


@flask_app.cli.command("test")
def test():
    """Runs the unit tests."""
    os.environ['FLASK_SERVER_ENV'] = 'test'
    import pytest
    pytest.main(['-v', 'app/tests'])


@flask_app.cli.command("create-first-user")
def create_first_user():
    """Creates the first admin user."""
    find_or_create_roles()
    first_user("password")
    print("First user created successfully.")


@flask_app.cli.command("find-or-create-roles")
def create_roles():
    """Ensures all roles exist in the database."""
    find_or_create_roles()
    print("Roles created successfully.")


@flask_app.cli.command("init-db")
def init_db():
    """Initialize the database with tables and seed data."""
    db.create_all()
    find_or_create_roles()
    first_user("password")
    seed_demo_data()
    print("Database initialized with tables, roles, admin user, and demo data.")


if __name__ == '__main__':
    flask_app.run(host='0.0.0.0', port=5000, debug=True)

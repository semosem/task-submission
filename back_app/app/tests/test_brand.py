"""
    EXAM TASK 2: Tests for the Brand CRUD endpoints.

    Covers create, read (single + list), update, soft-delete and search for the
    Brand endpoints, together with access-control and error cases.

    Endpoints under test:
    1. POST   /v1.0/brand/              - Create a new brand
    2. GET    /v1.0/brand/              - Get all brands
    3. GET    /v1.0/brand/<brand_id>    - Get a single brand
    4. PUT    /v1.0/brand/<brand_id>    - Update a brand
    5. DELETE /v1.0/brand/<brand_id>    - Soft-delete a brand
    6. POST   /v1.0/brand/search/<page> - Search/filter brands
"""


def _get_all_brands(client):
    """Helper: fetch the list of brands visible to the logged-in client."""
    response = client.get("/v1.0/brand/")
    assert response.status_code == 200
    return response.json["data"]["brands"]


def _find_brand_by_name(brands, name):
    """Helper: return the first brand dict matching a name, or None."""
    for brand in brands:
        if brand["name"] == name:
            return brand
    return None


def _login(client, email):
    """Helper: log the shared client in as a given user."""
    response = client.post("/v1.0/auth/login", json={"email": email, "password": "password"})
    assert response.status_code == 200
    return client


# --------------------------------------------------------------------------- #
# GET (list)
# --------------------------------------------------------------------------- #

def test_get_all_brands_as_super_admin(as_super_admin):
    """A super admin sees brands from every organization."""
    brands = _get_all_brands(as_super_admin)
    names = [b["name"] for b in brands]
    # Brands seeded for three different organizations
    assert "Benzatinor" in names   # TrueMed
    assert "Branderol" in names    # Customer Org 1
    assert "Brank" in names        # Customer Org 2


def test_get_all_brands_as_org_read_only_is_scoped(as_org_read_only):
    """A read-only user only sees brands belonging to their own organization."""
    brands = _get_all_brands(as_org_read_only)
    names = [b["name"] for b in brands]
    # customer.readonly belongs to Customer Org 1
    assert "Branderol" in names
    assert "Brandoni" in names
    # Should not see other organizations' brands
    assert "Benzatinor" not in names
    assert "Brank" not in names


# --------------------------------------------------------------------------- #
# POST (create)
# --------------------------------------------------------------------------- #

def test_create_brand_as_super_admin(as_super_admin):
    """A super admin can create a brand for any organization."""
    brands = _get_all_brands(as_super_admin)
    org_public_id = brands[0]["organization"]["public_id"]

    response = as_super_admin.post("/v1.0/brand/", json={
        "name": "New Test Brand",
        "description": "Created by test",
        "organization_id": org_public_id,
    })
    assert response.status_code == 201

    # The new brand should now be listed
    names = [b["name"] for b in _get_all_brands(as_super_admin)]
    assert "New Test Brand" in names


def test_create_brand_as_org_admin_for_own_org(as_org_admin):
    """An org admin can create a brand within their own organization."""
    # An org admin's GET listing surfaces their own org via any owned brand
    own_brand = _find_brand_by_name(_get_all_brands(as_org_admin), "Branderol")
    own_org_public_id = own_brand["organization"]["public_id"]

    response = as_org_admin.post("/v1.0/brand/", json={
        "name": "Org Admin Brand",
        "description": "Created by org admin",
        "organization_id": own_org_public_id,
    })
    assert response.status_code == 201


def test_create_brand_as_org_admin_for_other_org_forbidden(as_super_admin):
    """An org admin cannot create a brand for a different organization."""
    # Find a TrueMed brand (org the customer admin does NOT belong to) as super admin
    other_org_public_id = _find_brand_by_name(
        _get_all_brands(as_super_admin), "Benzatinor")["organization"]["public_id"]

    # Switch the shared client to the org admin and attempt the illegal create
    client = _login(as_super_admin, "customer.admin@truemedinc.com")
    response = client.post("/v1.0/brand/", json={
        "name": "Illegal Brand",
        "description": "Should be rejected",
        "organization_id": other_org_public_id,
    })
    assert response.status_code == 403


# --------------------------------------------------------------------------- #
# GET (single)
# --------------------------------------------------------------------------- #

def test_get_single_brand(as_super_admin):
    """Fetch a single brand by its public_id."""
    brand = _get_all_brands(as_super_admin)[0]
    public_id = brand["public_id"]

    response = as_super_admin.get("/v1.0/brand/%s" % public_id)
    assert response.status_code == 200
    assert response.json["data"]["brand"]["public_id"] == public_id


def test_get_nonexistent_brand_returns_404(as_super_admin):
    """Fetching a brand that does not exist returns 404."""
    response = as_super_admin.get("/v1.0/brand/does-not-exist")
    assert response.status_code == 404


def test_get_other_org_brand_as_read_only_forbidden(as_super_admin):
    """A read-only user cannot read a brand from another organization."""
    other_brand = _find_brand_by_name(_get_all_brands(as_super_admin), "Benzatinor")  # TrueMed brand

    client = _login(as_super_admin, "customer.readonly@truemedinc.com")
    response = client.get("/v1.0/brand/%s" % other_brand["public_id"])
    assert response.status_code == 403


# --------------------------------------------------------------------------- #
# PUT (update)
# --------------------------------------------------------------------------- #

def test_update_brand_as_super_admin(as_super_admin):
    """A super admin can update any brand."""
    brand = _get_all_brands(as_super_admin)[0]
    public_id = brand["public_id"]

    response = as_super_admin.put("/v1.0/brand/%s" % public_id, json={
        "name": "Updated Name",
        "description": "Updated description",
    })
    assert response.status_code == 200

    updated = as_super_admin.get("/v1.0/brand/%s" % public_id).json["data"]["brand"]
    assert updated["name"] == "Updated Name"
    assert updated["description"] == "Updated description"


def test_update_other_org_brand_as_org_admin_forbidden(as_super_admin):
    """An org admin cannot update a brand from another organization."""
    other_brand = _find_brand_by_name(_get_all_brands(as_super_admin), "Benzatinor")  # TrueMed brand

    client = _login(as_super_admin, "customer.admin@truemedinc.com")
    response = client.put("/v1.0/brand/%s" % other_brand["public_id"], json={
        "name": "Hacked",
        "description": "Should not work",
    })
    assert response.status_code == 403


# --------------------------------------------------------------------------- #
# DELETE (soft-delete)
# --------------------------------------------------------------------------- #

def test_delete_brand_soft_deletes(as_super_admin):
    """Deleting a brand removes it from subsequent list/get results."""
    brand = _find_brand_by_name(_get_all_brands(as_super_admin), "Benzator")
    public_id = brand["public_id"]

    response = as_super_admin.delete("/v1.0/brand/%s" % public_id)
    assert response.status_code == 200

    # No longer retrievable
    assert as_super_admin.get("/v1.0/brand/%s" % public_id).status_code == 404

    # No longer in the list
    names = [b["name"] for b in _get_all_brands(as_super_admin)]
    assert "Benzator" not in names


def test_delete_other_org_brand_as_org_admin_forbidden(as_super_admin):
    """An org admin cannot delete a brand from another organization."""
    other_brand = _find_brand_by_name(_get_all_brands(as_super_admin), "Benzatinor")  # TrueMed brand

    client = _login(as_super_admin, "customer.admin@truemedinc.com")
    response = client.delete("/v1.0/brand/%s" % other_brand["public_id"])
    assert response.status_code == 403


# --------------------------------------------------------------------------- #
# POST (search)
# --------------------------------------------------------------------------- #

def test_search_brands_by_name(as_super_admin):
    """Searching by name returns only matching brands."""
    response = as_super_admin.post("/v1.0/brand/search/1", json={
        "filter": {"name": "Branderol"}
    })
    assert response.status_code == 200
    brands = response.json["data"]["brands"]
    names = [b["name"] for b in brands]
    assert "Branderol" in names
    assert "Benzatinor" not in names


def test_search_brands_is_org_scoped_for_read_only(as_org_read_only):
    """Search results are scoped to the read-only user's organization."""
    response = as_org_read_only.post("/v1.0/brand/search/1", json={"filter": {}})
    assert response.status_code == 200
    names = [b["name"] for b in response.json["data"]["brands"]]
    # Only Customer Org 1 brands
    assert "Branderol" in names
    assert "Benzatinor" not in names
    assert "Brank" not in names

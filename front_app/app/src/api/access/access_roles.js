// Simplified role list for the interview app
// In the real app, this list is much larger and covers granular permissions.
const roleObjects = [
    { value: 'admin', text: 'Admin' },
    { value: 'organization_admin', text: 'Organization Admin' },
    { value: 'organization_read_only', text: 'Organization Read Only' },
    { value: 'brand_read', text: 'Brand Read' },
    { value: 'brand_write', text: 'Brand Write' },
    { value: 'product_read', text: 'Product Read' },
    { value: 'product_write', text: 'Product Write' },
    { value: 'instance_read', text: 'Instance Read' },
    { value: 'instance_write', text: 'Instance Write' },
    { value: 'scan_read', text: 'Scan Read' },
    { value: 'scan_write', text: 'Scan Write' },
    { value: 'access_all_organizations', text: 'Access All Organizations' }
];

export default {
    roleObjects: roleObjects
};

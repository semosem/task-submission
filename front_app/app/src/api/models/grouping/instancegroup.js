// instancegroup.js — Instance Group Model
//
// TODO: Implement this model following the same pattern as brand.js and product.js

import Services from '@/api/services';

let type = 'instance_group';

function parseFieldValues(content) {
    let { public_id, name, product, organization, package_type } = content;

    return {
        ...content,
        id: public_id,
        title: name,
        product_name: product ? product.name : '',
        organization_name: organization ? organization.name : '',
        type: content.type || package_type || ''
    };
}

function getID(id) {
    return Services.getID(type, id, null).then(response => {
        let content = response.data.instance_group;
        if (content != null) {
            return parseFieldValues(content);
        }
        return null;
    });
}

function getList(page = null) {
    let instanceGroups = [];

    return Services.getAll(type, page).then(response => {
        let content = response.data.instance_groups;
        for (let i in content) {
            let entry = parseFieldValues(content[i]);
            instanceGroups.push(entry);
        }

        return instanceGroups;
    });
}

function search(value, page) {
    let entries = [];
    let filters = Object.assign({}, value);

    // ListPageTemplate initially uses picker type names as filter values.
    if (filters.product === 'product_single') {
        filters.product = null;
        value.product = null;
    }

    return Services.search(type, filters, page).then(response => {
        let content = response.data.instance_groups;
        for (let i in content) {
            let entry = parseFieldValues(content[i]);
            entries.push(entry);
        }

        return {
            maxPages: response.meta.total_pages,
            entries: entries,
            total: response.meta.total_entries,
            resource_limit: response.meta.resource_limit
        };
    });
}

function searchFields() {
    return {
        name: null,
        product: 'product_single'
    };
}

function createArtworkTraining(training) {
    let { instance_group, artwork, verification_surfaces } = training;

    return Services.create(type, {
        name: instance_group.name,
        description: instance_group.description,
        product_id: instance_group.product_id,
        artwork,
        verification_surfaces
    });
}

const instanceGroup = new Services.Model(type, getList, getID);

instanceGroup.name = 'instance-groups';
instanceGroup.search = search;
instanceGroup.searchFields = searchFields;
instanceGroup.parseFieldValues = parseFieldValues;
instanceGroup.createArtworkTraining = createArtworkTraining;
instanceGroup.canSearch = true;
instanceGroup.canPaginate = true;

instanceGroup.tableHeaders = function () {
    return [
        { text: 'Name', value: 'name', sortable: false, type: 'text' },
        { text: 'Product', value: 'product_name', sortable: false, type: 'text' },
        { text: 'Type', value: 'type', sortable: false, type: 'text' },
    ];
};

export default instanceGroup;

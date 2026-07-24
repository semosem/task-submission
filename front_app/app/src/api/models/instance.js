// instance.js — Instance Model
//
// TODO: Implement this model following the same pattern as brand.js and product.js
//
//
// Look at product.js for a complete working example of this pattern.

import Services from '@/api/services';

let type = 'instance';

function parseFieldValues(content) {
    let { public_id, name, product, package_type } = content;

    return {
        ...content,
        id: public_id,
        title: name,
        product_name: product ? product.name : '',
        type: content.type || package_type || ''
    };
}

function getID(id) {
    return Services.getID(type, id, null).then(response => {
        let content = response.data.instance;
        if (content != null) {
            return parseFieldValues(content);
        }
        return null;
    });
}

function getList(page = null) {
    let instances = [];

    return Services.getAll(type, page).then(response => {
        let content = response.data.instances;
        for (let i in content) {
            let entry = parseFieldValues(content[i]);
            instances.push(entry);
        }

        return instances;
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
        let content = response.data.instances;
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

const instance = new Services.Model(type, getList, getID);

instance.name = 'instances';
instance.search = search;
instance.searchFields = searchFields;
instance.parseFieldValues = parseFieldValues;
instance.canSearch = true;
instance.canPaginate = true;

instance.tableHeaders = function () {
    return [
        { text: 'Name', value: 'name', sortable: false, type: 'text' },
        { text: 'Product', value: 'product_name', sortable: false, type: 'text' },
        { text: 'Type', value: 'type', sortable: false, type: 'text' },
    ];
};

export default instance;

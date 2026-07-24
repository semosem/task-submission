// product.js — Reference model (fully implemented)
//
// This model follows the same pattern as brand.js but demonstrates
// how to handle a model with a foreign key relationship (brand).

import Services from '@/api/services';
import i18n from '@/i18n';

let type = 'product';

function parseFieldValues(content){
    let entry = content;
    let brand_name = '';
    if(content.brand){
        brand_name = content.brand.name;
    }

    let organization = '';
    if(content.organization){
        organization = content.organization.name;
    }
    entry.id = content.public_id;
    entry.title = content.name;
    entry.brand_name = brand_name;
    entry.org_name = organization;
    entry.subtitle = entry.description + '<br>' + organization;
    entry.icon = 'collections_bookmark';

    return entry;
}

function getList(page=null) {
    let products = [];

    return Services.getAll(type, page).then(response => {
        let content = response.data.products;
        for (let i in content) {
            let entry = parseFieldValues(content[i]);
            products.push(entry);
        }

        let data = {
            maxPages: response.meta.total_pages,
            entries: products,
            total: response.meta.total_entries,
            resource_limit: response.meta.resource_limit
        };
        return data;
    });
}

function getID(id) {
    return Services.getID(type, id, null).then(response => {
        let content = response.data.product;
        if(content != null){
            return parseFieldValues(content);
        }
        return null;
    });
}

function search(value, page) {
    let entries = [];

    return Services.search(type, value, page).then(response => {
        let content = response.data.products;
        for (let i in content) {
            let entry = parseFieldValues(content[i]);
            entries.push(entry);
        }
        let data = {
            maxPages: response.meta.total_pages,
            entries: entries,
            total: response.meta.total_entries,
            resource_limit: response.meta.resource_limit
        };
        return data;
    });
}

function searchFields(){
    return {
        name: null
    };
}

// Create blueprint of model
const product = new Services.Model(type, getList, getID);

product.canSearch = true;
product.canPaginate = true;
product.search = search;
product.searchFields = searchFields;

product.name = 'products';
product.tableHeaders = function(){
    return [
        { text: 'Name', value: 'name', sortable: false, type: 'text' },
        { text: 'Description', value: 'description', sortable: false, type: 'text' },
        { text: 'Brand', value: 'brand_name', sortable: false, type: 'text' },
        { text: 'Organization', value: 'org_name', sortable: false, type: 'text' },
    ];
};

product.CreateFormTemplate = function() {
    return {
        title: i18n.t('create-product'),
        fields: [
            {text: 'brand', key: 'brand_id', component:'brand-picker', type: 'string', rules:[], required:true, value: null, include: false},
            {text: 'name', key: 'name', component:'v-text-field', type: 'string', rules:[], required:true, value: null, include: false},
            {text: 'description', key: 'description', component:'v-text-field', type: 'string', rules:[], required:true, value: null, include: false},
        ]
    };
};

export default product;

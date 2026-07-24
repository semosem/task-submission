// brand.js — Reference model (fully implemented)
//
// Study this file to understand the model pattern used throughout the app.
// Each model:
//   1. Defines a `type` string matching the API endpoint
//   2. Has a `parseFieldValues` function to normalize API responses
//   3. Has `getList`, `getID`, `search` functions that call Services.*
//   4. Creates a model instance via `new Services.Model(type, getList, getID)`
//   5. Attaches `tableHeaders`, `searchFields`, `CreateFormTemplate`, etc.

import Services from '@/api/services';
import i18n from '@/i18n';

let type = 'brand';

function parseFieldValues(content){
    let entry = content;
    entry.id = entry.public_id;
    entry.orgname = entry.organization ? entry.organization.name : '';
    entry.title = entry.name;
    entry.subtitle = entry.description + '<br>' + entry.orgname;
    entry.icon = 'local_pharmacy';

    // Flatten nested organization to just the name string for table display
    if (entry.organization && typeof entry.organization === 'object') {
        entry.organization = entry.organization.name;
    }

    return entry;
}

function getList() {
    let brands = [];

    return Services.getAll(type, null).then(response => {
        let content = response.data.brands;
    
        for (let i in content) {
            let entry = content[i];
            entry = parseFieldValues(entry);
            brands.push(entry);
        }

        return brands;
    });
}

function getID(id) {
    return Services.getID(type, id, null).then(response => {
        let content = response.data.brand;
        let entry = parseFieldValues(content);
        return entry;
    });
}

function search(value, page) {
    let entries = [];

    return Services.search(type, value, page).then(response => {
        let content = response.data.brands;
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
const brand = new Services.Model(type, getList, getID);

brand.name = 'brands';
brand.tableHeaders = function(){
    return [
        { text: 'Name', value: 'name', sortable: false, type: 'text' },
        { text: 'Description', value: 'description', sortable: false, type: 'text' },
        { text: 'Organization', value: 'orgname', sortable: false, type: 'text' },
    ];
};

brand.search = search;
brand.searchFields = searchFields;
brand.canSearch = true;
brand.canPaginate = true;


let formRules = {
    required: v => !!v || 'Field is required',
    maxlength: v => !v || v.length <= 256 || 'Max 256 characters',
};


brand.CreateFormTemplate = function() {
    return {
        title: i18n.t('create-brand'),
        fields: [
            {text: 'name', key: 'name', component:'v-text-field', type: 'string', rules:[formRules.required, formRules.maxlength], required:true, value: null, include: false},
            {text: 'description', key: 'description', component:'v-text-field', type: 'string', rules:[formRules.required, formRules.maxlength], required:true, value: null, include: false},
        ]
    };
};

brand.EditFormTemplate = function() {
    return {
        title: i18n.t('edit-brand'),
        fields: [
            {text: 'name', key: 'name', component:'v-text-field', type: 'string', rules:[formRules.required, formRules.maxlength], required: true, value: '', include: false},
            {text: 'description', key: 'description', component: 'v-text-field', type: 'string', rules:[formRules.required, formRules.maxlength], required: true, value: '', include: false},
        ]
    };
};

export default brand;

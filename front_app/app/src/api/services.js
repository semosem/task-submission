// =============================================================================
// services.js — Foundation for manipulating all objects in the database
// =============================================================================
//
// How to use:
// - Import Services
// - Services.getAll('brand')  — fetches all brands
// - Services.getID('brand', 'abc123')  — fetches brand by ID
//
// More recommended to utilize models than this directly.
// See api/models/*.js for model definitions that use these services.
//

import Axios from './apiconf';
import Request from '../api/functions/request';
import i18n from '@/i18n';

function getAll(type, data) {
    let parameters = null;
    if (data) {
        parameters = {
            'page': data
        };
    }

    const req = Axios.truemedAPI.get('/' + type + '/', {withCredentials: true, params: parameters});

    return Request.Send(req, null, null).then(response => {
        if (response.data == null) {
            response.data = [];
        }
        return response;
    });
}

function getID(type, id, data, parseFieldValues=null, jsonFieldNames=null) {
    let req = Axios.truemedAPI.get('/' + type + '/' + id, {withCredentials: true});
    return Request.Send(req, null, null).then(response => {
        if(parseFieldValues != null){
            let content = response.data[jsonFieldNames.single];
            let entry = parseFieldValues(content);
            return entry;
        }
        return response;
    });
}

function updateID(type, id, data) {
    const req = Axios.truemedAPI.put('/' + type + '/' + id, data, {withCredentials: true});
    let successMsg = i18n.t(type) + ' ' + i18n.t('updated');
    return Request.Send(req, successMsg, null);
}

function create(type, data, parseFieldValues=null, jsonFieldNames=null, progressHandler = null, skipErrorHandling = false) {

    const config = {
        withCredentials: true
    };
    
    if (progressHandler && typeof progressHandler === 'function') {
        config.onUploadProgress = (progressEvent) => {
            progressHandler(progressEvent);
        };
    }
    
    const req = Axios.truemedAPI.post('/' + type + '/', data, config);
    let successMsg = i18n.t(type) + ' ' + i18n.t('created');
    return Request.Send(req, successMsg, null, skipErrorHandling).then(response => {

        if(parseFieldValues != null){
            try {
                let content = response.data[jsonFieldNames.single];
                let entry = parseFieldValues(content); 
                return entry;
            } catch (error) {
                console.error('Error parsing created object:', error);
                return response;
            }
        }
        return response;
    });
}

function deleteID(type, id) {
    const req = Axios.truemedAPI.delete('/' + type + '/' + id, {withCredentials: true});
    let successMsg = i18n.t(type) + ' ' + i18n.t('deleted');
    return Request.Send(req, successMsg, null);
}

function search(type, vals, page, sort_by = null, descending = null, per_page=12, parseFieldValues=null, jsonFieldNames=null) {
    let values = Object.assign({}, vals);
    page = page || null;
    let data = {filter: null};
    if(values){
        let keys = Object.keys(values);
        for (let i = 0; i < keys.length; i++) {
            let key = keys[i];
            let val = values[key];

            if (val === null || val === '' || (Array.isArray(val) && val.length === 0)) {
                delete values[key];
            }
        }

        data = {filter: values, per_page: per_page};
    }   
    if(sort_by != null){
        data.sort_by = sort_by;
    }
    if(sort_by != null){
        data.sort_desc = descending;
    }

    let urlBuilder = '/' + type + '/search';
    if (page) {
        urlBuilder += '/' + page;
    }

    const req = Axios.truemedAPI.post(urlBuilder, data, {withCredentials:true});
    return Request.Send(req, null, null).then(response => {

        if (!response || response.data == null) {
            response = {};
            response.data = [];
            response.meta = {};
            response.meta.total_entries = 0;
            response.meta.total_pages = 0;
        }

        if(parseFieldValues != null && jsonFieldNames != null){
            let content = response.data[jsonFieldNames.plural];
            let entries = [];
            for (let i in content) {
                let entry = parseFieldValues(content[i]);
                entries.push(entry);
            }
            let data = {maxPages: response.meta.total_pages, entries: entries, total: response.meta.total_entries, resource_limit: response.meta.resource_limit};
            return data;
        }else {
            return response;
        }
    });
}


export default {
    getAll(type, data) {
        return getAll(type, data);
    },
    getID(type, id, data) {
        return getID(type, id, data);
    },
    updateID(type, id, data) {
        return updateID(type, id, data);
    },
    create(type, data, parseFieldValues = null, jsonFieldNames = null, progressHandler = null) {
        return create(type, data, parseFieldValues, jsonFieldNames, progressHandler);
    },
    search(type, value, page, sort_by = null, descending = null, per_page=12, parseFieldValues = null, jsonFieldNames = null) {
        return search(type, value, page, sort_by, descending, per_page, parseFieldValues, jsonFieldNames);
    },
    deleteID(type, id) {
        return deleteID(type, id);
    },
    //General object model that can be utilized as a blueprint for everything
    Model(name, getList, getId, parseFieldValues=null, jsonFieldNames=null) {

        function getRawID(id) {
            return getID(name, id, null);
        }

        function getRawList() {
            return getAll(name, null);
        }

        function createEntry(data, progressHandler = null, skipErrorHandling = false) {
            return create(name, data, parseFieldValues, jsonFieldNames, progressHandler, skipErrorHandling);
        }

        function updateEntry(id, data) {
            return updateID(name, id, data);
        }

        function deleteEntry(id) {
            return deleteID(name, id);
        }

        function searchEntries(data, page=1, sort_by = null, descending = null, per_page = 12) {
            return search(name, data, page, sort_by, descending, per_page, parseFieldValues, jsonFieldNames);
        }

        function canMultidelete(){
            return false;
        }
        function canMultiselect(){
            return false;
        }
        function canMultiedit() {
            return false;
        }

        //***Return functions for model***//

        this.name = name;
        this.type = name;

        if (getList) {
            this.getList = getList;
        } else {
            this.getList = getRawList;
        }
        if (getId) {
            this.getID = getId;
        } else {
            this.getID = function(id){
                return getID(name, id, null, parseFieldValues, jsonFieldNames);
            };
        }

        this.create = createEntry;
        this.deleteID = deleteEntry;
        this.updateID = updateEntry;
        this.search = searchEntries;
        this.canMultidelete = canMultidelete;
        this.canMultiselect = canMultiselect;
        this.canMultiedit = canMultiedit;

        this.getIDRaw = getRawID;
        this.getListRaw = getRawList;
    }
};

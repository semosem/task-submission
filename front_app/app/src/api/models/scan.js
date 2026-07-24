// scan.js — Scan (Result) Model
//
// TODO: Implement this model following the same pattern as brand.js and product.js
//
// A Scan represents an individual scan result within a Scan Group.
// API endpoint: /scan
//
// Required functions:
//   - parseFieldValues(content)  — normalize API response fields
//   - getID(id)                  — fetch a single scan by ticket_number
//   - search(value, page)        — search/filter scans with pagination
//   - searchFields()             — define filter field types
//   - tableHeaders()             — define DataTable columns
//
// Hints:
//   - API returns: response.data.scan (single), response.data.scans (list)
//   - ID field: ticket_number (NOT public_id — this is different from other models!)
//   - Fields: ticket_number, result, confidence, instance (object), scan_group_id, date_created
//   - Set content.id = content.ticket_number
//   - The search endpoint accepts: { product, instance, scan_group_id }

import Services from '@/api/services';
import i18n from '@/i18n';

let type = 'scan';

// TODO: Implement parseFieldValues
function parseFieldValues(content) {
    // Map ticket_number to id (note: NOT public_id!)
    // Map instance.name to instance_name if instance exists
    // Determine pass/fail status from result field
    return content;
}

// TODO: Implement getID
function getID(id) {
    return Services.getID(type, id, null).then(response => {
        // Parse response.data.scan
        return response;
    });
}

// TODO: Implement search
function search(value, page) {
    return Services.search(type, value, page).then(response => {
        // Parse response.data.scans
        // Return { maxPages, entries }
        return { maxPages: 0, entries: [] };
    });
}

// TODO: Implement searchFields
function searchFields() {
    return {
        // Hint: product: 'product_single'
    };
}

const scan = new Services.Model(type, null, getID);
scan.search = search;
scan.searchFields = searchFields;
scan.parseFieldValues = parseFieldValues;
scan.name = 'results';
scan.canSearch = true;
scan.canPaginate = true;

// TODO: Implement tableHeaders
scan.tableHeaders = function () {
    return [
        // Hint: Result, Instance, Confidence, Date columns
    ];
};

export default scan;

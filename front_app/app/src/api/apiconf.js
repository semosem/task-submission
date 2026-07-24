import axios from 'axios';

function buildBaseURLWithWorkspace(workspace){
    let builtBaseURL = 'https://api-' + workspace + '.truemed.cloud/v1.0';
    return builtBaseURL;
}

function buildFrontURLWithWorkspace(workspace){
    let builtBaseURL = 'https://admin-' + workspace + '.truemed.cloud';
    return builtBaseURL;
}

// Get current browser url
let url = window.location.href;

// Get current workspace from URL
// Workspace format: https://admin-[workspace].truemed.cloud
let workspace = null;
if(url.includes('admin-')){
    workspace = url.split('.')[0].split('-')[1];
}

let appMode = process.env.VUE_APP_MODE;

let baseURL = null;

if(workspace == null && appMode == 'dev'){
    baseURL = process.env.VUE_APP_API_ENDPOINT || 'http://localhost:5000/v1.0';
    console.log('In developer mode, setting baseURL to: ' + baseURL);
} else if (workspace == null && appMode != 'dev'){
    console.warn('Workspace is not set, this means URL is not in the correct format!');
    console.info('Setting limited access. Redirecting user to workspace selection page or other allowed page.');
} else {
    baseURL = buildBaseURLWithWorkspace(workspace);
}

const truemedAPI = axios.create({
    baseURL: baseURL,
    workspace: workspace
});

truemedAPI.interceptors.request.use(config => {
    const apikey = localStorage.getItem('truemed_api_key') || sessionStorage.getItem('truemed_api_key');
    const installId = localStorage.getItem('truemed_install_id') || sessionStorage.getItem('truemed_install_id');
    
    if (apikey) {
        config.headers['X-API-KEY'] = apikey;
    }
    if (installId) {
        config.headers['X-INSTALL-ID'] = installId;
    }
    
    return config;
});

truemedAPI.interceptors.response.use(response => {
    return response;
});

export default {
    truemedAPIURL: baseURL,
    truemedAPI: truemedAPI,
    truemedFrontURL: buildFrontURLWithWorkspace(workspace),
    buildBaseURLWithWorkspace: buildBaseURLWithWorkspace,
    buildFrontURLWithWorkspace: buildFrontURLWithWorkspace
};

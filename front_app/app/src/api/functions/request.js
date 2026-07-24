/*
    * Request = method (Axios request)
    * SuccessMsg = Message to be shown as an alert upon success
    * typeErrorMsg = Message to be shown as an alert when a type error occurs
    * skipErrorHandling = If true, error handling is skipped and the error is thrown to be handled by the caller
*/

import i18n from '@/i18n';

function SendRequest(request, successMsg, typeErrorMsg, skipErrorHandling = false) {

    return request.then(response => {
        if(successMsg){
            window.getApp.$emit('SUCCESS_RESOURCES', successMsg); 
        }
        return response.data;
    }).catch((e) => {
        if(skipErrorHandling){
            throw e;
        }
        let msg = i18n.t('error_connection_timeout');

        if(e.name == 'TypeError'){
            msg = e.message;

            if(typeErrorMsg){
                msg = typeErrorMsg;
            }   
            window.getApp.$emit('ERROR_RESOURCES', msg);
        }
        
        if (e.response){
            switch(e.response.status) {
            case 403:
                msg = i18n.t('error_code') + ' ' + e.response.status  + ' - ' + i18n.t('error_permission');
                break;
            case 500:
                msg = i18n.t('error_code') + ' ' + e.response.status  + ' - ' + i18n.t('error_internal');
                break;
            case 410:
                return 410;
            case 409:
                return 409;
            case 400:
                if(e.response.data && e.response.data.message){
                    msg = i18n.t('error_code') + ' ' + e.response.status  + ' - ' + e.response.data.message;
                }
                window.getApp.$emit('ERROR_RESOURCES', msg);
                return 400;
            case 429:
                msg = i18n.t('error_code') + ' ' + e.response.status  + ' - ' + i18n.t('error_flood') ;
                break;
            default:
                msg = i18n.t('error_code') + ' ' + e.response.status;
                break;
            }
        } else {
            msg = i18n.t('error_code') + ' ' + e.error_code + ' - ' + e.message;
        }
        
        window.getApp.$emit('ERROR_RESOURCES', msg);
        return false;
    });
}


export default {
    Send(request, successMsg, typeErrorMsg, skipErrorHandling = false) {
        return SendRequest(request, successMsg, typeErrorMsg, skipErrorHandling);
    }
};

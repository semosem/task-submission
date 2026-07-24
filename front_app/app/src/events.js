export default [
    {
        name: 'NORMAL_RESOURCES',
        callback: function (msg) {
            this.snackbar = {
                show: true,
                color: '',
                text: msg
            };
        },
    },
    {
        name: 'ERROR_RESOURCES',
        callback: function (msg) {
            this.snackbar = {
                show: true,
                color: 'error',
                text: msg
            };
        },
    },
    {
        name: 'WARNING_RESOURCES',
        callback: function (msg) {
            this.snackbar = {
                show: true,
                color: 'warning',
                text: msg
            };
        },
    },
    {
        name: 'SUCCESS_RESOURCES',
        callback: function (msg) {
            this.snackbar = {
                show: true,
                color: 'primary',
                text: msg
            };
        },
    }
];

module.exports = {
    lintOnSave: false,
    publicPath: './',
    pluginOptions: {
        i18n: {
            locale: 'en',
            fallbackLocale: 'en',
            localeDir: 'locales',
            enableInSFC: true
        }
    },
    configureWebpack: {
        devtool: 'source-map'
    }
};

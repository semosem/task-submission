function createLoadError(stage, error, fileDetails) {
    return {
        stage,
        cause: error,
        fileName: fileDetails.fileName,
        objectUrl: fileDetails.objectUrl,
    };
}

function loadPdfLibrary() {
    if (window.pdfjsLib) {
        return Promise.resolve(window.pdfjsLib);
    }

    return import(/* webpackIgnore: true */ '/scripts/pdf.min.mjs').then(pdfjsLib => {
        window.pdfjsLib = pdfjsLib;
        pdfjsLib.GlobalWorkerOptions.workerSrc = '/scripts/pdf.worker.min.mjs';
        return pdfjsLib;
    });
}

export function loadPdfFile(file) {
    let fileDetails;

    return Promise.resolve().then(() => {
        fileDetails = {
            fileName: file.name,
            objectUrl: URL.createObjectURL(file),
        };
        return file.arrayBuffer();
    }).catch(error => {
        return Promise.reject(createLoadError('read', error, fileDetails || {}));
    }).then(buffer => {
        return loadPdfLibrary().then(pdfjsLib => {
            return { buffer, pdfjsLib };
        }, error => {
            return Promise.reject(createLoadError('library', error, fileDetails));
        });
    }).then(result => {
        let loadingTask;

        try {
            loadingTask = result.pdfjsLib.getDocument({
                data: new Uint8Array(result.buffer),
                isEvalSupported: false,
            });
        } catch (error) {
            return Promise.reject(createLoadError('open', error, fileDetails));
        }

        return loadingTask.promise.then(pdfDocument => {
            return {
                pdfDocument,
                pageCount: pdfDocument.numPages,
                objectUrl: fileDetails.objectUrl,
                fileName: fileDetails.fileName,
            };
        }, error => {
            return Promise.reject(createLoadError('open', error, fileDetails));
        });
    });
}

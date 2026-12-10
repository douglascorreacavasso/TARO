'use strict';
// Apenas a edição pública: nenhuma resposta de API, dado pessoal ou mídia importada é armazenada pelo SW.
if(window.TARO_WEB && 'serviceWorker' in navigator && isSecureContext){navigator.serviceWorker.register('./sw.js').catch(e=>console.warn('Offline indisponível:',e));}

// Optional test preload for standard Node network entry points.
let attempts=0;
function blocked(){
 attempts++;
 throw Error('Unexpected network access');
}
globalThis.fetch=blocked;
require('node:net').Socket.prototype.connect=blocked;
require('node:dgram').createSocket=blocked;
for(const name of ['node:http','node:https']){
 const api=require(name);
 api.request=api.get=blocked;
}
for(const api of [require('node:dns'),require('node:dns/promises')]){
 for(const name of Object.keys(api))if(/^(lookup|resolve|reverse)/.test(name))api[name]=blocked;
}
require('node:module').syncBuiltinESMExports();
process.on('exit',()=>{
 console.error('Blocked network calls:',attempts);
 if(attempts)process.exitCode=1;
});

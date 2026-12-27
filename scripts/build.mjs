import {readFile,writeFile,mkdir,copyFile} from 'node:fs/promises';
const html=await readFile('frontend/index.html','utf8');const backend=await readFile('backend/api.mjs','utf8');
await mkdir('dist/server',{recursive:true});
await writeFile('dist/server/index.js',backend+'\nconst handler=createHandler('+JSON.stringify(html)+');\nexport default {fetch:handler};\n');
try{await mkdir('dist/.openai',{recursive:true});await copyFile('.openai/hosting.json','dist/.openai/hosting.json')}catch(e){if(e.code!=='ENOENT')throw e}

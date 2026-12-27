// The worker has no public domain. Rebuild its disposable SQLite from the exported flow.
const fs = require('node:fs'), {execFileSync,spawn} = require('node:child_process');
const wf = require('./prism.json');
const key = process.env.PRISM_N8N_TOKEN;
if (!key || key.length < 32) throw Error('Falta la clave privada de PRISM');
delete process.env.PRISM_N8N_TOKEN;
Object.assign(process.env, {
  N8N_DIAGNOSTICS_ENABLED:'false', N8N_COMMUNITY_PACKAGES_ENABLED:'false',
  N8N_VERSION_NOTIFICATIONS_ENABLED:'false', N8N_TEMPLATES_ENABLED:'false',
  N8N_DISABLE_UI:'true', N8N_PUBLIC_API_DISABLED:'true', N8N_LISTEN_ADDRESS:'::',
  N8N_PORT:'5678', N8N_RUNNERS_GRANT_TOKEN_TTL:'120',
  EXECUTIONS_DATA_SAVE_ON_ERROR:'none', EXECUTIONS_DATA_SAVE_ON_SUCCESS:'none'
});
wf.id='PrismFeedback001';
const id='PrismTokenCloud1', name='PRISM interno';
for (const node of wf.nodes) {
  if (['n8n-nodes-base.webhook','n8n-nodes-base.httpRequest'].includes(node.type))
    node.credentials = {httpHeaderAuth:{id,name}};
  if(node.type==='n8n-nodes-base.httpRequest')
    node.parameters.url='http://prism.railway.internal:8080/api/internal/analyze';
}
const tmp=fs.mkdtempSync('/tmp/prism-');
try {
  const cli=(...args)=>execFileSync('n8n',args,{stdio:'inherit'});
  fs.writeFileSync(tmp+'/auth.json',JSON.stringify([{id,name,type:'httpHeaderAuth',data:{name:'X-Prism-Token',value:key}}]),{mode:0o600});
  fs.writeFileSync(tmp+'/flow.json',JSON.stringify([wf]));
  cli('import:credentials','--input='+tmp+'/auth.json');
  cli('import:workflow','--input='+tmp+'/flow.json');
  cli('publish:workflow','--id='+wf.id);
} finally {fs.rmSync(tmp,{recursive:true,force:true});}
const worker=spawn('n8n',['start'],{stdio:'inherit'});
for(const sig of ['SIGINT','SIGTERM']) process.on(sig,()=>worker.kill(sig));
worker.on('exit',code=>process.exit(code??1));

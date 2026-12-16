#!/usr/bin/env node
/**
 * k8s_triage.js - Coleta rápida de evidências para troubleshooting em Kubernetes.
 *
 * Uso:
 *   node scripts/k8s_triage.js --namespace sre-lab --deployment sre-lab-app
 *
 * Observação: requer kubectl configurado no contexto atual.
 */

const { execSync } = require('child_process');

function parseArgs(argv) {
  const args = { namespace: 'sre-lab', deployment: 'sre-lab-app' };
  for (let i = 2; i < argv.length; i++) {
    const a = argv[i];
    if (a === '--namespace' || a === '-n') args.namespace = argv[++i];
    else if (a === '--deployment' || a === '-d') args.deployment = argv[++i];
    else if (a === '--help' || a === '-h') args.help = true;
  }
  return args;
}

function run(cmd) {
  console.log(`\n$ ${cmd}`);
  try {
    const out = execSync(cmd, { encoding: 'utf-8', stdio: ['ignore', 'pipe', 'pipe'], timeout: 30000 });
    console.log(out.trim() || '(sem saída)');
  } catch (err) {
    const stderr = (err.stderr || err.message || '').toString().trim();
    console.log(`[erro] ${stderr || 'falha ao executar comando'}`);
  }
}

function main() {
  const args = parseArgs(process.argv);
  if (args.help) {
    console.log('Uso: node scripts/k8s_triage.js --namespace <ns> --deployment <name>');
    process.exit(0);
  }

  console.log('=== SRE Lab - Kubernetes Triage ===');
  console.log(`namespace=${args.namespace} deployment=${args.deployment}`);
  console.log(`time=${new Date().toISOString()}`);

  run(`kubectl get ns ${args.namespace}`);
  run(`kubectl -n ${args.namespace} get pods -o wide`);
  run(`kubectl -n ${args.namespace} get deploy ${args.deployment} -o wide`);
  run(`kubectl -n ${args.namespace} describe deploy ${args.deployment}`);
  run(`kubectl -n ${args.namespace} get events --sort-by=.lastTimestamp | tail -n 30`);
  run(`kubectl -n ${args.namespace} get svc`);
  run(`kubectl -n ${args.namespace} top pods`);

  console.log('\nDicas:');
  console.log('- Para logs: kubectl -n <ns> logs deploy/<name> --tail=200');
  console.log('- Para logs do container anterior: kubectl -n <ns> logs <pod> --previous');
  console.log('- Para rollback: kubectl -n <ns> rollout undo deploy/<name>');
}

main();

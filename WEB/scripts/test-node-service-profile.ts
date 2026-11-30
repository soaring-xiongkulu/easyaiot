import assert from 'node:assert/strict';
import { readFileSync } from 'node:fs';
import { resolve } from 'node:path';
import ts from 'typescript';

const transpile = (source: string) =>
  ts.transpileModule(source, {
    compilerOptions: { module: ts.ModuleKind.CommonJS, target: ts.ScriptTarget.ES2020 },
  }).outputText;

const deployProfileJs = transpile(
  readFileSync(resolve(process.cwd(), 'src/utils/deployProfile.ts'), 'utf8').replace(
    /import\.meta\.env/g,
    '__viteEnv',
  ),
);

type DeployProfileModule = typeof import('../src/utils/deployProfile');

function loadDeployProfile(viteEnv: Record<string, string>): DeployProfileModule {
  const exports = {} as DeployProfileModule;
  new Function('exports', '__viteEnv', deployProfileJs)(exports, viteEnv);
  return exports;
}

const NFS_TAB_KEYS = ['20', '24', '22', '23'];
const profiles: Array<[string, string, boolean]> = [
  ['mini', 'false', false],
  ['mini', 'true', false],
  ['standard', 'false', true],
  ['full', 'false', true],
  ['full', 'true', false],
  ['', '', true],
];

for (const [profile, edgeStandalone, nodeServiceEnabled] of profiles) {
  const module = loadDeployProfile({
    VITE_GLOB_DEPLOY_PROFILE: profile,
    VITE_GLOB_EDGE_STANDALONE: edgeStandalone,
  });
  const label = `profile=${profile || '(unset)'} edgeStandalone=${edgeStandalone || '(unset)'}`;

  assert.equal(module.isNodeServiceEnabled(), nodeServiceEnabled, label);
  for (const tabKey of NFS_TAB_KEYS) {
    assert.equal(module.isCameraTabVisible(tabKey), nodeServiceEnabled, `${label} tab=${tabKey}`);
  }
  assert.equal(module.isCameraTabVisible('1'), true, `${label} 普通流媒体 Tab 必须保留`);
}

const deployProfileSh = readFileSync(
  resolve(process.cwd(), '../.scripts/docker/deploy_profile.sh'),
  'utf8',
);

function skippedDeviceServices(profile: string): string[] {
  const body = /device_skipped_services\(\) \{([\s\S]*?)\n\}/.exec(deployProfileSh)?.[1] ?? '';
  const branch = new RegExp(`\\n\\s*${profile}\\)\\s*\\n([\\s\\S]*?);;`).exec(body)?.[1] ?? '';
  return [...branch.matchAll(/skips\+=\(([^)]*)\)/g)].flatMap(([, list]) =>
    (list ?? '').trim().split(/\s+/),
  );
}

for (const profile of ['edge', 'mini', 'standard', 'full']) {
  assert.equal(
    skippedDeviceServices(profile).includes('iot-node'),
    profile === 'edge' || profile === 'mini',
    `${profile} 的 iot-node 部署策略与前端能力裁剪不一致`,
  );
}

console.log('node service deploy-profile contract tests passed');

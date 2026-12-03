#!/usr/bin/env node
/**
 * dsh-agent-mission-team 的安装与自更新入口。
 *
 * 用法：
 *   npx -y github:OOOm/agent-mission-team install
 *   npx -y github:OOOm/agent-mission-team update
 *
 * 命令只调用本机 `dsh plugin`（内部转发 pnpm），不直接改 profile 文件：
 * - 安装：dsh plugin --profile <p> add --save-exact <source>
 * - 更新：dsh plugin --profile <p> update --latest --save-exact <包名>
 *
 * pnpm 对 github: 依赖只在 `update` 时重新解析到默认分支的最新 commit，
 * 重复 `add` 会沿用锁文件里的旧 commit，所以已安装的远端渠道一律走 update；
 * 只有显式 --source 换渠道、或本地安装加 --force 切回远端源时才重新 add。
 */
import { readFile, readdir } from 'node:fs/promises';
import { homedir, tmpdir } from 'node:os';
import { isAbsolute, join, resolve } from 'node:path';
import { spawnSync } from 'node:child_process';

const PACKAGE_NAME = 'dsh-agent-mission-team';
const DEFAULT_SOURCE = 'github:OOOm/agent-mission-team';
const SOURCE_ENV = 'AGENT_MISSION_TEAM_SOURCE';
const LOCAL_SPEC = /^(?:link|file|workspace|portal):/i;

function usage() {
  console.log(`Usage:
  dsh-agent-mission-team install   [--profile <name>] [--source <spec>] [--force]
  dsh-agent-mission-team update    [--profile <name>] [--source <spec>] [--force]
  dsh-agent-mission-team uninstall [--profile <name>]
  dsh-agent-mission-team status    [--profile <name>]

Commands:
  install    安装到指定 profile；已安装时等同于 update（保持现有来源）
  update     重新解析并安装最新版本（本地 link 安装需 --force 才会切换）
  uninstall  从指定 profile 移除
  status     查看已安装的 profile、来源与版本

Options:
  --profile <name>  目标 profile；默认读取 DSH_PROFILE，或唯一已安装的 profile，
                    否则优先 desktop（存在时），最后回退 web
  --source <spec>   安装来源；默认 ${SOURCE_ENV}，否则 ${DEFAULT_SOURCE}
  --force           允许替换本地 link/目录安装

Examples:
  npx -y github:OOOm/agent-mission-team install --profile desktop
  npx -y github:OOOm/agent-mission-team update --profile desktop
  npx -y dsh-agent-mission-team@latest install --profile web   # 发布到 npm 后
  npx -y github:OOOm/agent-mission-team install --source .     # 本地目录
`);
}

function takeOption(args, name) {
  const inline = args.findIndex((arg) => arg.startsWith(`${name}=`));
  if (inline >= 0) {
    const value = args[inline].slice(name.length + 1);
    args.splice(inline, 1);
    if (!value) throw new Error(`${name} 需要参数值`);
    return value;
  }
  const index = args.indexOf(name);
  if (index < 0) return undefined;
  const value = args[index + 1];
  if (!value || value.startsWith('--')) throw new Error(`${name} 需要参数值`);
  args.splice(index, 2);
  return value;
}

function takeFlag(args, name) {
  const index = args.indexOf(name);
  if (index < 0) return false;
  args.splice(index, 1);
  return true;
}

async function dshHome() {
  return process.env.DSH_HOME || join(homedir(), '.dsh');
}

async function profileDir(profile) {
  return join(await dshHome(), 'profiles', profile);
}

async function readManifest(profile) {
  const file = join(await profileDir(profile), 'package.json');
  try {
    return JSON.parse(await readFile(file, 'utf8'));
  } catch (error) {
    if (error?.code === 'ENOENT') return null;
    throw new Error(`无法读取 Harness 配置 ${file}：${error.message}`);
  }
}

/** pnpm 在 profile 目录里执行，相对路径必须先按调用者目录解析。 */
function resolveSource(source) {
  const relative = source === '.' || source === '..'
    || source.startsWith('./') || source.startsWith('../')
    || source.startsWith('.\\') || source.startsWith('..\\');
  return relative ? resolve(process.cwd(), source) : source;
}

function isLocalSpec(spec) {
  return typeof spec === 'string'
    && (LOCAL_SPEC.test(spec) || spec.startsWith('.') || isAbsolute(spec));
}

/** 已安装时返回来源；仅在 bundles 列表里出现时 spec 为 null。 */
function installedSpec(manifest) {
  if (!manifest) return null;
  const dependency = manifest.dependencies?.[PACKAGE_NAME];
  const bundles = manifest.dsh?.profile?.bundles;
  const bundled = Array.isArray(bundles) && bundles.includes(PACKAGE_NAME);
  if (typeof dependency === 'string' && dependency) return { spec: dependency, bundled };
  if (bundled) return { spec: null, bundled };
  return null;
}

async function installedVersion(profile) {
  try {
    const manifest = JSON.parse(
      await readFile(join(await profileDir(profile), 'node_modules', PACKAGE_NAME, 'package.json'), 'utf8'),
    );
    return typeof manifest.version === 'string' ? manifest.version : null;
  } catch {
    return null;
  }
}

async function listProfiles() {
  const dir = join(await dshHome(), 'profiles');
  try {
    const entries = await readdir(dir, { withFileTypes: true });
    return entries
      .filter((entry) => entry.isDirectory() && !entry.name.startsWith('.'))
      .map((entry) => entry.name)
      .sort();
  } catch (error) {
    if (error?.code === 'ENOENT') return [];
    throw new Error(`无法读取 Harness profile 目录 ${dir}：${error.message}`);
  }
}

async function findInstalledProfiles() {
  const found = [];
  for (const name of await listProfiles()) {
    const manifest = await readManifest(name);
    const state = installedSpec(manifest);
    if (state) found.push({ name, spec: state.spec });
  }
  return found;
}

async function resolveProfile(explicit) {
  if (explicit) return explicit;
  if (process.env.DSH_PROFILE) return process.env.DSH_PROFILE;
  const installed = await findInstalledProfiles();
  if (installed.length === 1) return installed[0].name;
  if (installed.length > 1) {
    const names = installed.map((item) => item.name).join(', ');
    throw new Error(`多个 profile 已安装（${names}），请用 --profile 指定目标。`);
  }
  const profiles = await listProfiles();
  return profiles.includes('desktop') ? 'desktop' : 'web';
}

function quoteWindowsArgument(value) {
  return /[\s"]/.test(value) ? `"${value.replaceAll('"', '""')}"` : value;
}

function runDsh(args) {
  const options = { cwd: tmpdir(), stdio: 'inherit', windowsHide: true };
  const result = process.platform === 'win32'
    ? spawnSync(['dsh', ...args].map(quoteWindowsArgument).join(' '), { ...options, shell: true })
    : spawnSync('dsh', args, options);
  if (result.error?.code === 'ENOENT') {
    throw new Error('找不到 dsh 命令，请先安装 DeepSeek Harness，并确保 dsh 在 PATH 中。');
  }
  if (result.error) throw result.error;
  if (result.status !== 0) throw new Error(`dsh 退出，状态码 ${result.status ?? 1}`);
}

function printRestartHint(profile) {
  console.log(`\n重启后生效：${profile === 'desktop' ? '重启 DSH Desktop。' : `重启该 profile 的 Harness（dsh --profile ${profile}）。`}`);
  console.log(`确认组合结果：dsh --profile ${profile} --dump-config | grep agent-mission-team-skills`);
}

async function report(profile, before) {
  const after = await installedVersion(profile);
  if (before && after && before !== after) {
    console.log(`\n版本：${before} → ${after}`);
  } else {
    console.log(`\n${PACKAGE_NAME} 当前版本：${after ?? '未知'}`);
  }
  printRestartHint(profile);
}

function localInstallError(profile, spec) {
  return new Error(
    `profile「${profile}」当前是本地目录安装（${spec}），npx 更新不会覆盖它。\n`
    + '如需切换到远端源，请加 --force；只想更新本地副本时，直接修改该目录即可（该 bundle 的 skill provider 已开启 watch）。',
  );
}

async function install({ profile, source, force }) {
  const manifest = await readManifest(profile);
  const current = installedSpec(manifest);
  const target = source ?? resolveSource(process.env[SOURCE_ENV] ?? DEFAULT_SOURCE);
  if (current?.spec && isLocalSpec(current.spec) && !force) {
    throw localInstallError(profile, current.spec);
  }
  const before = await installedVersion(profile);
  if (current && !source) {
    // 已安装且未显式指定来源：保持原渠道，只刷新到最新。
    runDsh(['plugin', '--profile', profile, 'update', '--latest', '--save-exact', PACKAGE_NAME]);
  } else if (current?.spec === target) {
    runDsh(['plugin', '--profile', profile, 'update', '--latest', '--save-exact', PACKAGE_NAME]);
  } else {
    runDsh(['plugin', '--profile', profile, 'add', '--save-exact', target]);
  }
  await report(profile, before);
}

async function update({ profile, source, force }) {
  const manifest = await readManifest(profile);
  const current = installedSpec(manifest);
  if (!current) {
    throw new Error(`profile「${profile}」尚未安装 ${PACKAGE_NAME}，请先运行 install。`);
  }
  const local = Boolean(current.spec && isLocalSpec(current.spec));
  if (local && !force) throw localInstallError(profile, current.spec);
  if (local || (source && source !== current.spec)) {
    // 本地 link/目录安装加 --force：install() 在 source=undefined 时会「保持原渠道」，
    // 所以这里必须解析出显式目标源，才会真正执行 add 换渠道。
    const target = source ?? resolveSource(process.env[SOURCE_ENV] ?? DEFAULT_SOURCE);
    return install({ profile, source: target, force });
  }
  const before = await installedVersion(profile);
  runDsh(['plugin', '--profile', profile, 'update', '--latest', '--save-exact', PACKAGE_NAME]);
  await report(profile, before);
}

async function uninstall({ profile }) {
  const manifest = await readManifest(profile);
  if (!installedSpec(manifest)) {
    console.log(`profile「${profile}」未安装 ${PACKAGE_NAME}，无需卸载。`);
    return;
  }
  runDsh(['plugin', '--profile', profile, 'remove', PACKAGE_NAME]);
  console.log(`\n已从 profile「${profile}」移除 ${PACKAGE_NAME}。`);
  printRestartHint(profile);
}

async function status(profile) {
  const targets = [];
  if (profile) {
    const state = installedSpec(await readManifest(profile));
    targets.push({ name: profile, spec: state?.spec ?? null, installed: Boolean(state) });
  } else {
    for (const name of await listProfiles()) {
      const state = installedSpec(await readManifest(name));
      if (state) targets.push({ name, spec: state.spec, installed: true });
    }
  }

  if (targets.length === 0) {
    console.log(`未在任何 profile 中检测到 ${PACKAGE_NAME}。`);
    return;
  }
  for (const target of targets) {
    if (!target.installed) {
      console.log(`profile「${target.name}」：未安装`);
      continue;
    }
    const spec = target.spec ?? '(仅出现在 bundles 列表)';
    const local = isLocalSpec(target.spec) ? '，本地目录安装' : '';
    console.log(`profile「${target.name}」：${spec}${local}，版本 ${(await installedVersion(target.name)) ?? '未知'}`);
  }
}

async function main() {
  const args = process.argv.slice(2);
  const command = args.shift();

  if (!command || command === '-h' || command === '--help' || command === 'help') {
    usage();
    return;
  }
  if (command === '-v' || command === '--version' || command === 'version') {
    const manifest = JSON.parse(await readFile(new URL('../package.json', import.meta.url), 'utf8'));
    console.log(manifest.version);
    return;
  }

  const profileArg = takeOption(args, '--profile');
  const sourceArg = takeOption(args, '--source');
  const force = takeFlag(args, '--force');
  if (args.length > 0) throw new Error(`无法识别的参数：${args.join(' ')}`);

  const source = sourceArg === undefined ? undefined : resolveSource(sourceArg);
  if (command !== 'install' && command !== 'update' && (source !== undefined || force)) {
    throw new Error(`${command} 不接受 --source 或 --force`);
  }

  if (command === 'install') {
    await install({ profile: await resolveProfile(profileArg), source, force });
  } else if (command === 'update') {
    await update({ profile: await resolveProfile(profileArg), source, force });
  } else if (command === 'uninstall' || command === 'remove') {
    await uninstall({ profile: await resolveProfile(profileArg) });
  } else if (command === 'status') {
    await status(profileArg);
  } else {
    throw new Error(`无法识别的命令：${command}（可用：install、update、uninstall、status）`);
  }
}

main().catch((error) => {
  console.error(`dsh-agent-mission-team: ${error.message}`);
  process.exitCode = 1;
});

// Live bridge to execute unmodified thedotmack/claude-mem TypeScript resolvers
// (getProjectContext & withCheckoutProjects) under Node 22+ --experimental-transform-types.

import { registerHooks } from 'node:module';
import { existsSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

registerHooks({
  resolve(specifier, context, nextResolve) {
    if (specifier.endsWith('.js') && context.parentURL?.startsWith('file:')) {
      const parentDir = path.dirname(fileURLToPath(context.parentURL));
      const tsPath = path.resolve(parentDir, specifier.slice(0, -3) + '.ts');
      if (existsSync(tsPath)) {
        return { url: pathToFileURL(tsPath).href, shortCircuit: true };
      }
    }
    return nextResolve(specifier, context);
  }
});

const args = process.argv.slice(2);
const claudeMemRoot = args[0];
const targetCwd = args[1];
const projectNameSource = args[2] || 'path';

if (!claudeMemRoot || !targetCwd) {
  console.error('Usage: node --experimental-transform-types claude_mem_bridge.mjs <claudeMemRoot> <cwd> [path|git-remote]');
  process.exit(2);
}

// Isolate from any host Claude Code / claude-mem environment overrides
delete process.env.CLAUDE_PROJECT_DIR;
delete process.env.CLAUDE_MEM_PROJECT_ENVIRONMENTS;
process.env.CLAUDE_MEM_PROJECT_NAME_SOURCE = projectNameSource;

const projectNameUrl = pathToFileURL(path.join(claudeMemRoot, 'src', 'utils', 'project-name.ts')).href;
const scopeUrl = pathToFileURL(path.join(claudeMemRoot, 'src', 'servers', 'checkout-search-scope.ts')).href;

const { getProjectContext } = await import(projectNameUrl);
const { withCheckoutProjects } = await import(scopeUrl);

const context = getProjectContext(targetCwd);
const scopedQuery = withCheckoutProjects({ project: context.primary }, context);

console.log(JSON.stringify({
  cwd: targetCwd,
  projectNameSource,
  context,
  scopedQuery,
}));

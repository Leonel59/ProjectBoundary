// Live bridge executing UNMODIFIED @modelcontextprotocol/server-memory
// KnowledgeGraphManager directly from external/mcp-servers/src/memory/index.ts
// via Node 22 --experimental-transform-types (zero npm install required).

import { registerHooks } from 'node:module';
import { existsSync } from 'node:fs';
import { fileURLToPath, pathToFileURL } from 'node:url';
import path from 'node:path';

// Minimal stubs only for MCP transport/schema imports unused by KnowledgeGraphManager
const ZOD_STUB = `
const schema = new Proxy(() => schema, {
  get(_, prop) {
    if (prop === 'safeParse') return (v) => ({ success: true, data: v });
    if (prop === 'parse') return (v) => v;
    return schema;
  }
});
export const z = schema;
`;
const STUB_URLS = new Map([
  ['@modelcontextprotocol/server', 'data:text/javascript,export class McpServer {}; export default {};'],
  ['@modelcontextprotocol/server/stdio', 'data:text/javascript,export function serveStdio() {};'],
  ['zod', 'data:text/javascript,' + encodeURIComponent(ZOD_STUB)],
]);

registerHooks({
  resolve(specifier, context, nextResolve) {
    if (STUB_URLS.has(specifier)) {
      return { url: STUB_URLS.get(specifier), shortCircuit: true };
    }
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

// Isolate from any host MEMORY_FILE_PATH or graph limit overrides
delete process.env.MEMORY_FILE_PATH;
delete process.env.MEMORY_MAX_ENTITIES;
delete process.env.MEMORY_MAX_RELATIONS;
delete process.env.MEMORY_MAX_FILE_BYTES;

// Read JSON batch request from stdin
let rawInput = '';
for await (const chunk of process.stdin) {
  rawInput += chunk;
}

const req = JSON.parse(rawInput);
const mcpIndexUrl = pathToFileURL(path.join(req.mcpMemoryRoot, 'index.ts')).href;
const { KnowledgeGraphManager } = await import(mcpIndexUrl);

const results = [];
for (const op of req.operations) {
  const mgr = new KnowledgeGraphManager(op.memoryFilePath);
  if (op.action === 'create_entities') {
    const created = await mgr.createEntities(op.entities);
    results.push({ id: op.id, created });
  } else if (op.action === 'add_observations') {
    const added = await mgr.addObservations(op.observations);
    results.push({ id: op.id, added });
  } else if (op.action === 'search_nodes') {
    const graph = await mgr.searchNodes(op.query);
    results.push({ id: op.id, graph });
  } else if (op.action === 'read_graph') {
    const graph = await mgr.readGraph();
    results.push({ id: op.id, graph });
  } else {
    throw new Error(`Unsupported MCP operation: ${op.action}`);
  }
}

console.log(JSON.stringify({ ok: true, results }));

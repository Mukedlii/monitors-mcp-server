#!/usr/bin/env node
/* Thin launcher: the server itself is Python 3.10+ (stdlib only).
   Spawns server.py with the same stdio so MCP clients can use npx. */
const { spawn } = require('child_process');
const path = require('path');
const server = path.join(__dirname, '..', 'server.py');
const child = spawn('python3', [server], { stdio: 'inherit' });
child.on('exit', (code) => process.exit(code == null ? 1 : code));
child.on('error', (e) => {
  console.error('monitors-mcp-server: failed to start python3 — Python 3.10+ is required. ' + e.message);
  process.exit(1);
});

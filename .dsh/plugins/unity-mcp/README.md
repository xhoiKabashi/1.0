# Unity editor bridge

This local DSH bundle makes the existing `mcp-unity` editor bridge available to the
current web profile through the official MCP manager, with on-demand tool loading.

## Requirements

- The `dsh-unity-mcp` bundle stays installed. Its vendored MCP server is the process
  launched by this configuration.
- The game project is open in the Unity editor, the `com.gamelovers.mcp-unity`
  package is resolved, and **Tools → MCP Unity → Server Window → Start Server** is
  running on port 8090.
- The package version is pinned to mcp-unity 1.4.0, matching the vendored 1.4.0
  server. Do not upgrade only one side.

## Use

Ask for `mcp__unity__load_tools` to load the editor tools for the current agent, then
use the `mcp__unity__*` tools. If Unity is closed, loading or calling a tool fails with
a connection error; open Unity, start the server, and retry.

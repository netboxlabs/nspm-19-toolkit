# Putting authorized AI to work on the inventory

NSPM-19 sec. 2(a) directs agencies to take its actions "using SI models and SI-enabled tools as authorized, appropriate, and effective." Whichever AI models your agency has authorized, they are only as useful as the data they can reach. An accurate, structured inventory in NetBox gives those models something trustworthy to reason over.

## The open source NetBox MCP Server

The [NetBox MCP Server](https://github.com/netboxlabs/netbox-mcp-server) is a free, open source (Apache 2.0) [Model Context Protocol](https://modelcontextprotocol.io/) server maintained by NetBox Labs. It is **read-only**. It lets any MCP-capable AI client query NetBox objects, search, read change history, and find free address space. It works with NetBox Community, NetBox Enterprise, and NetBox Cloud.

### Setup

1. In NetBox, create a dedicated user for the assistant. Give it **view-only** permissions, limited to the object types it needs (IPAM, DCIM, virtualization). Create a read-only API token for that user.
2. Run the server where your authorized AI client runs. With [uv](https://docs.astral.sh/uv/):
   ```bash
   NETBOX_URL=https://netbox.example.gov/ NETBOX_TOKEN=<token> uvx netbox-mcp-server
   ```
3. Register it with your MCP client. [`mcp.json.example`](mcp.json.example) shows the common JSON format. The server's README covers specific clients and HTTP transport.

### Handling the data (sec. 2(b))

The assistant sees whatever the token can see, and anything the model reads leaves NetBox. Before you connect a model, confirm with your ISSO that the model and its hosting are authorized for the sensitivity of your inventory data. A self-hosted or agency-authorized model endpoint keeps the data inside your boundary.

## Prompts mapped to the memo

The guide's [Putting authorized AI to work](../../docs/authorized-ai.md#prompts-mapped-to-the-memo) page has example prompts for each memo task. They work with any MCP-capable assistant connected to a NetBox that the NSPM-19 bootstrap has prepared. Treat the answers as leads, and check anything the model tells you against NetBox before you act on it or report it.

## Agent Skills

[NetBox Agent Skills](https://github.com/netboxlabs/skills) are open source (Apache 2.0) instructions that help AI agents work with NetBox correctly: its data model, its API, and common workflows. Add them to agent frameworks that support skills.

## When you need more

The open source MCP server is read-only by design. For commercial options, see [Next steps with NetBox Labs](../../docs/next-steps.md).

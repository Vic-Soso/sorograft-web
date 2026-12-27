# Module: rpc

**Code:** `web/src/rpc.ts`. **Label:** `module:rpc`

`fetchContractWasm(engine, contractId, rpcUrl)` makes two JSON-RPC `getLedgerEntries` calls: the contract instance (key from `engine.instanceKey`) and then its code (key from `engine.codeKey`). It returns the wasm via `engine.codeWasm`. Errors are turned into sentences a user can act on: unreachable server, RPC error, entry not found.

`NETWORKS` maps dropdown values to RPC URLs. Only testnet has a default; see [configuration](../configuration.md).

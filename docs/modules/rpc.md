# Module: rpc

**Code:** `web/src/rpc.ts`. **Label:** `module:rpc`

`fetchContractWasm(engine, contractId, rpcUrl)` makes two JSON-RPC `getLedgerEntries` calls: the contract instance (key from `engine.instanceKey`) and then its code (key from `engine.codeKey`). It returns the wasm via `engine.codeWasm`. `fetchWasmByHash(engine, hash, rpcUrl)` skips the instance and asks for the code by its 64-hex wasm hash (key from `engine.codeKeyFromHash`), which is how upgrade proposals reference new code that is installed but not yet used by any contract. `fetchWasm` picks between the two from the input's shape and returns the wasm with its hash (SHA-256 via Web Crypto), which the panel shows after the size; hovering it shows the full hash. It also returns the host that answered (`rpcHost`), so with a custom URL the status confirms which server was queried, both while fetching and after. A 429, 502, 503 or 504 is retried once, after the server's `Retry-After` (capped at 5 s) or 1 s (`retryDelay`). Errors are turned into sentences a user can act on: unreachable server, RPC error, entry not found.

`NETWORKS` maps dropdown values to RPC URLs. Only testnet has a default; see [configuration](../configuration.md).

# Troubleshooting

**"could not load the sorograft engine (404)"**
`web/public/sorograft.wasm` is missing. Run `npm run engine`.

**"`X` is not a contract ID (C...)"**
Contract IDs start with `C` and are 56 characters long. Account IDs (`G...`) are not contracts.

**"not found on this network"**
Either the contract is on another network or its instance entry has been archived. Check the network dropdown, or restore the entry with stellar-cli.

**"this is a Stellar Asset Contract"**
Stellar Asset Contracts are built into the protocol and have no wasm, so there is nothing to compare.

**"could not reach https://…"**
You're offline, or the RPC server doesn't allow browser requests (CORS). Try another provider.

**A change I made is not reported**
soroban-sdk drops types no function uses from the contract spec. See sorograft's [limitations](https://github.com/sorograft-labs/sorograft/blob/main/docs/limitations.md).

## "… answered 429 twice" (or 502, 503, 504)

The RPC is rate limiting you or is overloaded. The page already waited and retried once. Wait a minute and fetch again, or pick a custom RPC URL from another provider.

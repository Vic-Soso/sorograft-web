// Fetches a deployed contract's wasm over Stellar RPC: the contract
// instance gives the wasm hash, the code entry gives the wasm. Ledger keys
// are built and decoded by the engine, so no Stellar JS SDK is needed.

import type { Engine } from "./engine";

export const NETWORKS: Record<string, string> = {
  testnet: "https://soroban-testnet.stellar.org",
};

async function getLedgerEntry(rpcUrl: string, key: string): Promise<string> {
  let res: Response;
  try {
    res = await fetch(rpcUrl, {
      method: "POST",
      headers: { "content-type": "application/json" },
      body: JSON.stringify({ jsonrpc: "2.0", id: 1, method: "getLedgerEntries", params: { keys: [key] } }),
    });
  } catch {
    throw new Error(`could not reach ${rpcUrl} (offline, or the server does not allow browser requests)`);
  }
  if (!res.ok) throw new Error(`${rpcUrl} answered ${res.status}`);
  const body = (await res.json()) as {
    result?: { entries?: { xdr: string }[] };
    error?: { message?: string };
  };
  if (body.error) throw new Error(`RPC error: ${body.error.message ?? "unknown"}`);
  const entry = body.result?.entries?.[0];
  if (!entry) throw new Error("not found on this network (wrong network, or the entry has been archived)");
  return entry.xdr;
}

export async function fetchContractWasm(engine: Engine, contractId: string, rpcUrl: string): Promise<Uint8Array> {
  const instance = await getLedgerEntry(rpcUrl, engine.instanceKey(contractId));
  const code = await getLedgerEntry(rpcUrl, engine.codeKey(instance));
  return engine.codeWasm(code);
}

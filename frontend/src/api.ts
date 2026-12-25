import type { EngineData } from './types'

async function request(token: string, path: string, body?: object, key = "", simulation = "success") {
  const res = await fetch('/api/' + path, {
    method: body ? 'POST' : 'GET',
    headers: { Authorization: 'Bearer ' + token, ...(key && { 'Idempotency-Key': key, Simulation: simulation }), 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw Error(res.status + ' ' + JSON.stringify((await res.json()).detail))
  return res.json()
}

export async function refresh(token: string, path?: string, body?: object, key = "", simulation = "success"): Promise<EngineData> {
  if (path) await request(token, path, body, key, simulation)
  const keys = ['outcome','bootstrap','inbox','trap','permissions','replay','leads','audit']
  return Object.fromEntries(await Promise.all(keys.map(async k => [k, await request(token, k)])))
}

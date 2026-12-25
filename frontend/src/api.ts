import type { EngineData } from './types'

async function request(path: string, body?: object) {
  const res = await fetch('/api/' + path, {
    method: body ? 'POST' : 'GET',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(body),
  })
  if (!res.ok) throw Error(res.status + ' ' + JSON.stringify((await res.json()).detail))
  return res.json()
}

export async function refresh(path?: string, body?: object): Promise<EngineData> {
  if (path) await request(path, body)
  const keys = ['outcome','bootstrap','inbox','trap','permissions','replay','leads','audit']
  return Object.fromEntries(await Promise.all(keys.map(async k => [k, await request(k)])))
}

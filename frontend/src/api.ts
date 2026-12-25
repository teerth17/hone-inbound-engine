import type { EngineData, RecordRow } from './types'

async function request(token: string, path: string, body?: object, key = '', simulation = 'success') {
  const res = await fetch('/api/' + path, {
    method: body ? 'POST' : 'GET',
    headers: {
      Authorization: 'Bearer ' + token,
      ...(key && { 'Idempotency-Key': key, Simulation: simulation }),
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(body),
  }).catch(() => { throw Error('Connection lost. Refresh to verify saved state before retrying.') })
  if (!res.ok) {
    const messages: Record<number,string> = {
      401: 'Invalid demo token. Paste only the value for your role.',
      403: 'Permission denied. Switch to ' + (key ? 'Engine to submit leads.' : path.endsWith('/retry') ? 'FDE to retry delivery.' : 'AE to review leads.'),
      409: key ? 'This event already has different input. Select New event for a separate submission.' : 'This action is no longer available. Refresh to check the lead.',
      422: 'Invalid request. Check the event and try again.',
    }
    throw Error(messages[res.status] ?? 'Request failed. Refresh to verify saved state.')
  }
  return res.json()
}

export async function refresh(token: string, path?: string, body?: object, key = '', simulation = 'success') {
  const result: RecordRow | undefined = path ? await request(token, path, body, key, simulation) : undefined
  const keys = ['outcome','bootstrap','inbox','trap','permissions','replay','leads','audit']
  try {
    const data: EngineData = Object.fromEntries(await Promise.all(keys.map(async k => [k, await request(token, k)])))
    return {data, result}
  } catch (error) {
    if (result) throw Error('Action saved. Refresh to load updated records.')
    throw error
  }
}

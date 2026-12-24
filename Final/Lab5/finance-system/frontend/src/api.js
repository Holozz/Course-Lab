export async function api(path, method = 'GET', payload) {
  const options = { method }
  if (payload !== undefined) {
    options.headers = { 'Content-Type': 'application/json' }
    options.body = JSON.stringify(payload)
  }
  let response
  try {
    response = await fetch('/api' + path, options)
  } catch {
    throw new Error('连接失败，请确认 Java 服务正在运行。')
  }
  const result = (response.headers.get('content-type') || '').includes('application/json')
    ? await response.json()
    : null
  if (!response.ok) throw new Error(result?.message || '操作失败，请检查 Java 服务是否已启动。')
  return result
}

export function money(value) {
  if (value == null) return '—'
  const [whole, cents = ''] = String(value).split('.')
  return whole.replace(/\B(?=(\d{3})+(?!\d))/g, ',') + '.' + cents.padEnd(2, '0')
}

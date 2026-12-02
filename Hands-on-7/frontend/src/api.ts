export type Device = {
  device_id: string
  name: string
  device_type: string
  ip_address: string
  status: 'online' | 'offline'
}

export type DeviceCreate = Omit<Device, 'status'>

export type DeviceAnalytics = {
  total_devices: number
  online_devices: number
  offline_devices: number
  by_type: { device_type: string; total: number; online: number; offline: number }[]
  total_alerts: number
  alerts_by_device: { device_id: string; name: string; alert_count: number }[]
  repeated_alert_devices: { device_id: string; name: string; alert_count: number }[]
  latest_alerts: { id: number; device_id: string; name: string; message: string; timestamp: string }[]
}

export async function getAnalytics(signal: AbortSignal): Promise<DeviceAnalytics> {
  const response = await fetch('/analytics/devices', { signal })
  if (!response.ok) throw new Error('Unable to load analytics')
  return response.json() as Promise<DeviceAnalytics>
}

export async function listDevices(params: URLSearchParams, signal: AbortSignal): Promise<Device[]> {
  const query = params.toString()
  const response = await fetch(`/devices${query ? `?${query}` : ''}`, { signal })
  if (!response.ok) throw new Error('Unable to load devices')
  return response.json() as Promise<Device[]>
}

export async function createDevice(device: DeviceCreate): Promise<Device> {
  const response = await fetch('/devices', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(device),
  })
  if (!response.ok) {
    const body: unknown = await response.json().catch(() => null)
    if (typeof body === 'object' && body !== null && 'detail' in body) {
      const detail = body.detail
      if (typeof detail === 'string') throw new Error(detail)
      if (Array.isArray(detail)) {
        const messages = detail.map((item: { loc?: string[]; msg?: string }) =>
          `${item.loc?.at(-1) ?? 'Field'}: ${(item.msg ?? 'Invalid value').replace('Value error, ', '')}`,
        )
        throw new Error(messages.join('; '))
      }
    }
    throw new Error('Unable to register the device. Please try again.')
  }
  return response.json() as Promise<Device>
}
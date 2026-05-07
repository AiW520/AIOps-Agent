import React from 'react'

export default function MonitorPanel({ data }) {
  if (!data) {
    return (
      <div className="empty-state" style={{ padding: 80 }}>
        <div className="spinner" style={{ margin: '0 auto 16px' }} />
        <p>正在采集系统数据...</p>
      </div>
    )
  }

  return (
    <div>
      <div className="monitor-grid">
        <div className="monitor-card cpu fade-in">
          <div className="monitor-icon">🖥️</div>
          <div className="monitor-label">CPU 使用率</div>
          <div className="monitor-value">{data.cpu_percent}%</div>
          <div className="progress-bar-bg">
            <div
              className="progress-bar-fill cpu"
              style={{ width: `${Math.min(data.cpu_percent, 100)}%` }}
            />
          </div>
        </div>

        <div className="monitor-card mem fade-in">
          <div className="monitor-icon">🧠</div>
          <div className="monitor-label">内存使用率</div>
          <div className="monitor-value">{data.memory_percent}%</div>
          <div className="monitor-sub">
            {data.memory_used_gb}GB / {data.memory_total_gb}GB
          </div>
          <div className="progress-bar-bg">
            <div
              className="progress-bar-fill mem"
              style={{ width: `${Math.min(data.memory_percent, 100)}%` }}
            />
          </div>
        </div>

        <div className="monitor-card disk fade-in">
          <div className="monitor-icon">💾</div>
          <div className="monitor-label">磁盘使用率</div>
          <div className="monitor-value">{data.disk_percent}%</div>
          <div className="monitor-sub">
            {data.disk_used_gb}GB / {data.disk_total_gb}GB
          </div>
          <div className="progress-bar-bg">
            <div
              className="progress-bar-fill disk"
              style={{ width: `${Math.min(data.disk_percent, 100)}%` }}
            />
          </div>
        </div>
      </div>

      <div className="card" style={{ background: 'var(--bg-card)' }}>
        <div className="card-header">
          <span className="card-header-icon">📈</span>
          <span className="card-header-title">系统状态总览</span>
        </div>
        <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr 1fr', gap: 20, textAlign: 'center' }}>
          <div>
            <div style={{ fontSize: 11, color: '#64748b', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 4 }}>
              CPU 状态
            </div>
            <div style={{ fontSize: 14, color: data.cpu_percent > 80 ? '#ef4444' : data.cpu_percent > 60 ? '#f59e0b' : '#10b981' }}>
              {data.cpu_percent > 80 ? '⚠️ 高负载' : data.cpu_percent > 60 ? '⚡ 中等负载' : '✅ 正常运行'}
            </div>
          </div>
          <div>
            <div style={{ fontSize: 11, color: '#64748b', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 4 }}>
              内存状态
            </div>
            <div style={{ fontSize: 14, color: data.memory_percent > 80 ? '#ef4444' : data.memory_percent > 60 ? '#f59e0b' : '#10b981' }}>
              {data.memory_percent > 80 ? '⚠️ 内存不足' : data.memory_percent > 60 ? '⚡ 内存偏高' : '✅ 内存充足'}
            </div>
          </div>
          <div>
            <div style={{ fontSize: 11, color: '#64748b', textTransform: 'uppercase', letterSpacing: 1, marginBottom: 4 }}>
              磁盘状态
            </div>
            <div style={{ fontSize: 14, color: data.disk_percent > 80 ? '#ef4444' : data.disk_percent > 60 ? '#f59e0b' : '#10b981' }}>
              {data.disk_percent > 80 ? '⚠️ 磁盘告急' : data.disk_percent > 60 ? '⚡ 磁盘偏高' : '✅ 磁盘正常'}
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}

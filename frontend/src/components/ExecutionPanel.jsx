import React from 'react'

export default function ExecutionPanel({ results }) {
  if (results.length === 0) {
    return (
      <div className="card execution-panel">
        <div className="card-header">
          <span className="card-header-icon">⚡</span>
          <span className="card-header-title">命令执行日志</span>
        </div>
        <div className="empty-state" style={{ padding: 20 }}>
          <p style={{ fontSize: 13 }}>执行命令后输出将显示在此处</p>
        </div>
      </div>
    )
  }

  return (
    <div className="card execution-panel">
      <div className="card-header">
        <span className="card-header-icon">⚡</span>
        <span className="card-header-title">命令执行日志</span>
      </div>
      {results.map((res, idx) => (
        <div key={idx} className={`exec-result fade-in ${res.success ? 'success' : 'failure'}`}>
          <div className="exec-header">
            <code className="exec-command">$ {res.command}</code>
            <span className="exec-time">{res.timestamp}</span>
          </div>
          {res.stdout && (
            <div className="exec-output">{res.stdout.slice(-200)}</div>
          )}
          {res.stderr && (
            <div className="exec-output" style={{ color: '#ef4444' }}>
              {res.stderr.slice(-200)}
            </div>
          )}
          <div style={{ fontSize: 11, marginTop: 4, color: res.success ? '#10b981' : '#ef4444' }}>
            {res.success ? '✅ 执行成功' : `❌ 执行失败 (exit: ${res.exit_code})`}
          </div>
        </div>
      ))}
    </div>
  )
}

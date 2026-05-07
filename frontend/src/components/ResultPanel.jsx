import React from 'react'

const PRIORITY_LABELS = {
  '紧急': 'critical',
  '高': 'high',
  '中': 'medium',
  '低': 'low',
}

export default function ResultPanel({ errors, rootCauses, solutions, onExecute, analyzing }) {
  return (
    <div className="card" style={{ flex: 1, overflowY: 'auto' }}>
      <div className="card-header">
        <span className="card-header-icon">📊</span>
        <span className="card-header-title">分析结果</span>
      </div>

      {analyzing && (
        <div className="empty-state">
          <div className="spinner" style={{ margin: '0 auto 16px' }} />
          <p>Agent 正在分析中...</p>
        </div>
      )}

      {!analyzing && errors.length === 0 && rootCauses.length === 0 && solutions.length === 0 && (
        <div className="empty-state">
          <div className="empty-icon">🔍</div>
          <p>等待分析结果...</p>
        </div>
      )}

      {errors.length > 0 && (
        <div className="result-section">
          <div className="result-section-title">
            <span>🐛 错误摘要</span>
            <span className="result-badge error">{errors.length}</span>
          </div>
          {errors.map((err, idx) => (
            <div key={idx} className="error-item">
              <div style={{ fontWeight: 600, marginBottom: 4 }}>
                <span className="result-badge error" style={{ marginRight: 8 }}>
                  {err.severity || err.type || 'ERROR'}
                </span>
                {err.type}
              </div>
              <div style={{ fontSize: 13, color: '#94a3b8' }}>
                {err.message}
                {err.count > 1 && <span style={{ marginLeft: 8, color: '#64748b' }}>×{err.count}</span>}
              </div>
              {err.affected_component && (
                <div style={{ fontSize: 11, color: '#64748b', marginTop: 4 }}>
                  影响组件: {err.affected_component}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {rootCauses.length > 0 && (
        <div className="result-section">
          <div className="result-section-title">
            <span>🎯 根因分析</span>
            <span className="result-badge warn">{rootCauses.length}</span>
          </div>
          {rootCauses.map((cause, idx) => (
            <div key={idx} className="cause-item">
              <div style={{ fontWeight: 600, marginBottom: 4 }}>{cause.cause}</div>
              <div style={{ fontSize: 12, color: '#94a3b8', marginBottom: 4 }}>
                置信度: {cause.confidence}%
              </div>
              {cause.affected_scope && (
                <div style={{ fontSize: 11, color: '#64748b' }}>
                  影响范围: {cause.affected_scope}
                </div>
              )}
            </div>
          ))}
        </div>
      )}

      {solutions.length > 0 && (
        <div className="result-section">
          <div className="result-section-title">
            <span>💡 修复方案</span>
            <span className="result-badge info">{solutions.length}</span>
          </div>
          {solutions.map((sol, idx) => (
            <div key={idx} className="solution-item">
              <div className="solution-header">
                <span className="solution-title">{sol.title}</span>
                <span className={`priority-badge ${PRIORITY_LABELS[sol.priority] || 'medium'}`}>
                  {sol.priority}
                </span>
              </div>
              <div style={{ fontSize: 13, color: '#94a3b8', marginBottom: 10 }}>
                {sol.description}
              </div>
              {sol.commands && sol.commands.map((cmd, cidx) => (
                <div key={cidx}>
                  <div className="command-block">
                    <code className="command-text">$ {cmd.command}</code>
                    <button
                      className="btn-execute"
                      onClick={() => onExecute(cmd.command, cmd.target)}
                    >
                      ▶ 执行
                    </button>
                  </div>
                  {cmd.description && (
                    <div className="command-desc">{cmd.description}</div>
                  )}
                </div>
              ))}
              {sol.risk_level && (
                <div style={{ fontSize: 11, color: '#64748b', marginTop: 8 }}>
                  风险等级: {sol.risk_level}
                </div>
              )}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

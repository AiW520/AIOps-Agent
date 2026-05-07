import React from 'react'

const AGENT_ICONS = {
  '日志分析Agent': '📋',
  '故障定位Agent': '🔬',
  '修复方案Agent': '💡',
}

const AGENT_COLORS = {
  '日志分析Agent': '#00d4ff',
  '故障定位Agent': '#f59e0b',
  '修复方案Agent': '#8b5cf6',
}

export default function AgentFlow({ steps, currentAgent, streamContent }) {
  if (steps.length === 0) {
    return (
      <div className="card agent-flow">
        <div className="card-header">
          <span className="card-header-icon">🔗</span>
          <span className="card-header-title">Agent 执行链路</span>
        </div>
        <div className="empty-state">
          <div className="empty-icon">⚡</div>
          <p>输入日志后点击「开始智能分析」</p>
          <p style={{ fontSize: 12, marginTop: 8 }}>
            Log Agent → Root Cause Agent → Solution Agent
          </p>
        </div>
      </div>
    )
  }

  return (
    <div className="card agent-flow">
      <div className="card-header">
        <span className="card-header-icon">🔗</span>
        <span className="card-header-title">Agent 执行链路</span>
      </div>

      <div className="agent-steps">
        {steps.map((step, idx) => {
          const isRunning = currentAgent === step.agent
          const displayContent = streamContent[step.agent] || step.content

          return (
            <div
              key={idx}
              className={`agent-step fade-in ${isRunning ? 'running' : step.status === 'completed' ? 'completed' : ''}`}
            >
              <div className="agent-step-icon">{AGENT_ICONS[step.agent] || '🤖'}</div>
              <div className="agent-step-body">
                <div className="agent-step-header">
                  <span className="agent-step-name" style={{ color: AGENT_COLORS[step.agent] }}>
                    {step.agent}
                  </span>
                  <span className={`agent-step-badge ${isRunning ? 'running' : 'completed'}`}>
                    {isRunning ? '⏳ 推理中...' : '✅ 完成'}
                  </span>
                </div>
                {displayContent && (
                  <div className={`agent-step-content ${isRunning ? 'typing-cursor' : ''}`}>
                    {displayContent.slice(-300)}
                  </div>
                )}
              </div>
            </div>
          )
        })}
      </div>
    </div>
  )
}

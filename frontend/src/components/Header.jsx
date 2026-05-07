import React from 'react'

export default function Header({ activeTab, onTabChange }) {
  const tabs = [
    { id: 'analyze', label: '智能分析', icon: '🔍' },
    { id: 'monitor', label: '系统监控', icon: '📊' },
    { id: 'history', label: '历史记录', icon: '📋' },
  ]

  return (
    <header className="header">
      <div className="header-brand">
        <span className="header-logo">🤖</span>
        <div>
          <div className="header-title">AIOps-Agent</div>
          <div className="header-subtitle">Intelligent Operations</div>
        </div>
      </div>

      <nav className="header-nav">
        {tabs.map((tab) => (
          <button
            key={tab.id}
            className={`nav-btn ${activeTab === tab.id ? 'active' : ''}`}
            onClick={() => onTabChange(tab.id)}
          >
            <span>{tab.icon}</span>
            <span>{tab.label}</span>
          </button>
        ))}
      </nav>
    </header>
  )
}

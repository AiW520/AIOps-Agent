import React, { useEffect, useState } from 'react'
import { getHistory, getHistoryDetail, deleteHistory } from '../services/api.js'

export default function HistoryPanel({ onLoadRecord }) {
  const [records, setRecords] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    loadRecords()
  }, [])

  const loadRecords = async () => {
    try {
      setLoading(true)
      const data = await getHistory()
      setRecords(data.records || [])
    } catch (e) {
      console.error('History fetch error:', e)
    } finally {
      setLoading(false)
    }
  }

  const handleDelete = async (sessionId, e) => {
    e.stopPropagation()
    try {
      await deleteHistory(sessionId)
      setRecords((prev) => prev.filter((r) => r.session_id !== sessionId))
    } catch (err) {
      console.error('Delete error:', err)
    }
  }

  const handleLoad = async (record) => {
    try {
      const detail = await getHistoryDetail(record.session_id)
      onLoadRecord({ ...record, ...detail })
    } catch (e) {
      onLoadRecord(record)
    }
  }

  if (loading) {
    return (
      <div className="empty-state" style={{ padding: 80 }}>
        <div className="spinner" style={{ margin: '0 auto 16px' }} />
        <p>加载历史记录...</p>
      </div>
    )
  }

  if (records.length === 0) {
    return (
      <div className="card">
        <div className="card-header">
          <span className="card-header-icon">📋</span>
          <span className="card-header-title">历史记录</span>
        </div>
        <div className="empty-state">
          <div className="empty-icon">📭</div>
          <p>暂无历史分析记录</p>
          <p style={{ fontSize: 12, marginTop: 8 }}>进行一次日志分析后，记录将显示在此处</p>
        </div>
      </div>
    )
  }

  return (
    <div className="card">
      <div className="card-header">
        <span className="card-header-icon">📋</span>
        <span className="card-header-title">
          历史记录
          <span className="result-badge info" style={{ marginLeft: 8 }}>
            {records.length}
          </span>
        </span>
      </div>

      <div className="history-list">
        {records.map((record) => (
          <div
            key={record.session_id}
            className="history-item fade-in"
            onClick={() => handleLoad(record)}
          >
            <div className="history-left">
              <span className="history-icon">📄</span>
              <div className="history-info">
                <span className="history-session">{record.session_id?.slice(0, 8)}...</span>
                <span className="history-preview">
                  {record.log_preview || '无预览'}
                </span>
                <div className="history-meta">
                  <span>🐛 错误: {record.error_count}</span>
                  <span>💡 方案: {record.solution_count}</span>
                  <span>{record.timestamp?.slice(0, 19)}</span>
                </div>
              </div>
            </div>
            <div className="history-right">
              <span style={{ fontSize: 12, color: '#64748b' }}>点击加载</span>
              <button
                className="btn btn-danger"
                style={{ padding: '4px 12px', fontSize: 12 }}
                onClick={(e) => handleDelete(record.session_id, e)}
              >
                删除
              </button>
            </div>
          </div>
        ))}
      </div>
    </div>
  )
}

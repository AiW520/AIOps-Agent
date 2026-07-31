import React, { useRef } from 'react'

export default function LogInput({ value, onChange, onAnalyze, analyzing }) {
  const fileRef = useRef(null)
  const handleFileUpload = async (e) => {
    const file = e.target.files?.[0]
    if (!file) return
    if (file.size > 512 * 1024) {
      window.alert('日志文件不能超过 512 KiB')
      e.target.value = ''
      return
    }

    // The browser-side bound prevents FileReader from retaining an arbitrary file.
    const reader = new FileReader()
    reader.onload = (ev) => {
      onChange(ev.target.result)
    }
    reader.onerror = () => window.alert('日志文件读取失败')
    reader.readAsText(file)
  }

  return (
    <div className="card log-input-card">
      <div className="card-header">
        <span className="card-header-icon">📄</span>
        <span className="card-header-title">日志输入</span>
      </div>

      <textarea
        className="log-textarea"
        value={value}
        onChange={(e) => onChange(e.target.value)}
        placeholder={`在此粘贴日志内容...\n\n示例：\n2024-01-15 10:23:45 ERROR [nginx] connect() failed (111: Connection refused)\n2024-01-15 10:23:46 WARN [app] Memory usage exceeds 85%\n2024-01-15 10:23:47 FATAL [database] Disk I/O error on /dev/sdb1\n...`}
        disabled={analyzing}
      />

      <div className="log-input-actions">
        <button
          className="btn btn-primary"
          onClick={onAnalyze}
          disabled={analyzing || !value.trim()}
        >
          {analyzing ? (
            <>
              <span className="spinner" />
              分析中...
            </>
          ) : (
            <>
              🚀 开始智能分析
            </>
          )}
        </button>

        <input
          type="file"
          ref={fileRef}
          onChange={handleFileUpload}
          accept=".log,.txt,.json,.csv"
          style={{ display: 'none' }}
        />
        <label
          className="file-upload-label"
          onClick={() => fileRef.current?.click()}
        >
          📁 上传日志文件
        </label>
      </div>
    </div>
  )
}

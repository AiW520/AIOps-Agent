import React, { useState, useRef, useEffect, useCallback } from 'react'
import Header from './components/Header.jsx'
import LogInput from './components/LogInput.jsx'
import AgentFlow from './components/AgentFlow.jsx'
import ResultPanel from './components/ResultPanel.jsx'
import ExecutionPanel from './components/ExecutionPanel.jsx'
import MonitorPanel from './components/MonitorPanel.jsx'
import HistoryPanel from './components/HistoryPanel.jsx'
import { analyzeLogSSE, executeCommand, getMonitorData } from './services/api.js'

export default function App() {
  const [activeTab, setActiveTab] = useState('analyze')
  const [logContent, setLogContent] = useState('')
  const [analyzing, setAnalyzing] = useState(false)
  const [sessionId, setSessionId] = useState(null)
  const [agentSteps, setAgentSteps] = useState([])
  const [currentAgent, setCurrentAgent] = useState(null)
  const [streamContent, setStreamContent] = useState({})
  const [errors, setErrors] = useState([])
  const [rootCauses, setRootCauses] = useState([])
  const [solutions, setSolutions] = useState([])
  const [monitorData, setMonitorData] = useState(null)
  const [executeResults, setExecuteResults] = useState([])
  const abortRef = useRef(null)

  useEffect(() => {
    let interval
    if (activeTab === 'monitor') {
      loadMonitor()
      interval = setInterval(loadMonitor, 3000)
    }
    return () => clearInterval(interval)
  }, [activeTab])

  const loadMonitor = async () => {
    try {
      const data = await getMonitorData()
      setMonitorData(data)
    } catch (e) {
      console.error('Monitor fetch error:', e)
    }
  }

  const handleAnalyze = useCallback(() => {
    if (!logContent.trim()) return
    if (abortRef.current) abortRef.current.abort()

    setAnalyzing(true)
    setAgentSteps([])
    setCurrentAgent(null)
    setStreamContent({})
    setErrors([])
    setRootCauses([])
    setSolutions([])
    setExecuteResults([])

    abortRef.current = analyzeLogSSE(
      logContent,
      (event) => {
        switch (event.type) {
          case 'step_start':
            setCurrentAgent(event.agent)
            setAgentSteps((prev) => [
              ...prev,
              { agent: event.agent, status: 'running', content: '' },
            ])
            break
          case 'token':
            setStreamContent((prev) => ({
              ...prev,
              [event.agent]: (prev[event.agent] || '') + event.content,
            }))
            break
          case 'step_complete':
            setAgentSteps((prev) =>
              prev.map((s) =>
                s.agent === event.agent
                  ? { ...s, status: 'completed', content: event.content }
                  : s
              )
            )
            setCurrentAgent(null)
            break
          case 'analysis_complete':
            setSessionId(event.session_id)
            if (event.data) {
              setErrors(event.data.errors || [])
              setRootCauses(event.data.root_causes || [])
              setSolutions(event.data.solutions || [])
            }
            setAnalyzing(false)
            break
          case 'error':
            setAnalyzing(false)
            break
          default:
            break
        }
      },
      (error) => {
        console.error('SSE error:', error)
        setAnalyzing(false)
      },
      () => {
        setAnalyzing(false)
      }
    )
  }, [logContent])

  const handleExecute = async (command, target) => {
    if (!sessionId) return
    try {
      const result = await executeCommand(sessionId, command, target)
      setExecuteResults((prev) => [...prev, { ...result, timestamp: new Date().toLocaleTimeString() }])
    } catch (e) {
      console.error('Execute error:', e)
      setExecuteResults((prev) => [
        ...prev,
        { command, stdout: '', stderr: String(e), exit_code: -1, success: false, timestamp: new Date().toLocaleTimeString() },
      ])
    }
  }

  const handleLoadHistory = (record) => {
    setLogContent(record.log_content || '')
    setActiveTab('analyze')
    if (record.errors) setErrors(record.errors)
    if (record.root_causes) setRootCauses(record.root_causes)
    if (record.solutions) setSolutions(record.solutions)
    setSessionId(record.session_id)
  }

  return (
    <div className="app">
      <Header activeTab={activeTab} onTabChange={setActiveTab} />

      <main className="main-content">
        {activeTab === 'analyze' && (
          <div className="analyze-layout">
            <div className="left-panel">
              <LogInput
                value={logContent}
                onChange={setLogContent}
                onAnalyze={handleAnalyze}
                analyzing={analyzing}
              />
              <AgentFlow
                steps={agentSteps}
                currentAgent={currentAgent}
                streamContent={streamContent}
              />
            </div>
            <div className="right-panel">
              <ResultPanel
                errors={errors}
                rootCauses={rootCauses}
                solutions={solutions}
                onExecute={handleExecute}
                analyzing={analyzing}
              />
              <ExecutionPanel
                results={executeResults}
              />
            </div>
          </div>
        )}

        {activeTab === 'monitor' && (
          <MonitorPanel data={monitorData} />
        )}

        {activeTab === 'history' && (
          <HistoryPanel onLoadRecord={handleLoadHistory} />
        )}
      </main>
    </div>
  )
}

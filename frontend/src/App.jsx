import React, { useState } from 'react'
import { useStore } from './store'
import Header from './components/Header'
import CameraView from './components/CameraView'
import ResultCard from './components/ResultCard'
import HistoryPanel from './components/HistoryPanel'
import Landing from './components/Landing'
import './App.css'

export default function App() {
  const { activeTab, setActiveTab, result } = useStore()
  const [showLanding, setShowLanding] = useState(true)

  if (showLanding) {
    return <Landing onEnter={() => setShowLanding(false)} />
  }

  return (
    <div className="app-layout">
      <Header onHome={() => setShowLanding(true)} />

      <nav className="tab-nav">
        {['camera', 'history'].map((tab) => (
          <button
            key={tab}
            className={`tab-btn ${activeTab === tab ? 'active' : ''}`}
            onClick={() => setActiveTab(tab)}
          >
            {tab === 'camera' ? '🎥 Analyse' : '📋 History'}
          </button>
        ))}
      </nav>

      <main className="main-content">
        {activeTab === 'camera' && (
          <div className="camera-layout">
            <CameraView />
            {result && <ResultCard result={result} />}
          </div>
        )}
        {activeTab === 'history' && <HistoryPanel />}
      </main>
    </div>
  )
}
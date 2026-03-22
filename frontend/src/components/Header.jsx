import React from 'react'
import './Header.css'

export default function Header({ onHome }) {
  return (
    <header className="header">
      <div className="header-inner">
        <button className="logo" onClick={onHome} style={{ background: 'none', border: 'none', cursor: 'pointer', padding: 0 }}>
          <span className="logo-icon">◈</span>
          <span className="logo-text">MoodMatch<span className="logo-ai">AI</span></span>
        </button>
        <p className="tagline">Emotion-aware music curation via EfficientNet + YouTube</p>
        <div className="header-badge">
          <span className="dot" />
          LIVE
        </div>
      </div>
    </header>
  )
}
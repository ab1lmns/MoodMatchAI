import React, { useState, useRef, useEffect } from 'react'
import { useCamera } from '../hooks/useCamera'
import { useStore } from '../store'
import { detectEmotion, matchMood } from '../services/api'
import './CameraView.css'

const EMOTION_EMOJI = {
  happy: '😄', sad: '😢', angry: '😠',
  fear: '😨', surprise: '😮', disgust: '🤢', neutral: '😐',
}

const EMOTION_COLOR = {
  happy: '#FFD93D', sad: '#6C9BCF', angry: '#FF4D4D',
  fear: '#9B59B6', surprise: '#FF8C42', disgust: '#27AE60', neutral: '#95A5A6',
}

export default function CameraView() {
  const { videoRef, startCamera, stopCamera, captureFrame } = useCamera()
  const { isStreaming, isAnalyzing, liveEmotion, error,
    setStreaming, setAnalyzing, setResult, setLiveEmotion, setError } = useStore()

  const pollRef = useRef(null)
  const [countdown, setCountdown] = useState(null)

  const handleStart = async () => {
    try {
      await startCamera()
      setStreaming(true)
      pollRef.current = setInterval(async () => {
        try {
          const blob = await captureFrame()
          if (!blob) return
          const result = await detectEmotion(blob)
          setLiveEmotion(result)
        } catch (_) {}
      }, 1500)
    } catch (e) {
      setError('Camera access denied.')
    }
  }

  const handleStop = () => {
    stopCamera()
    setStreaming(false)
    clearInterval(pollRef.current)
    setLiveEmotion(null)
  }

  const handleAnalyse = async () => {
    if (isAnalyzing) return
    setAnalyzing(true)
    for (let i = 3; i >= 1; i--) {
      setCountdown(i)
      await new Promise(r => setTimeout(r, 800))
    }
    setCountdown(null)
    try {
      const blob = await captureFrame()
      const result = await matchMood(blob)
      setResult(result)
    } catch (e) {
      setError('Analysis failed. Is the backend running?')
    } finally {
      setAnalyzing(false)
    }
  }

  useEffect(() => () => { stopCamera(); clearInterval(pollRef.current) }, [])

  const emotion = liveEmotion?.emotion
  const color = emotion ? EMOTION_COLOR[emotion] : '#a78bfa'

  return (
    <div className="cam-card" style={{ '--ec': color }}>
      <div className="cam-feed-wrap">
        <video ref={videoRef} autoPlay playsInline muted
          className={`cam-feed ${isStreaming ? 'active' : ''}`} />

        {!isStreaming && (
          <div className="cam-placeholder">
            <div className="cam-icon-wrap">
              <svg width="40" height="40" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.5">
                <path d="M15 10l4.553-2.069A1 1 0 0121 8.82v6.36a1 1 0 01-1.447.89L15 14M3 8a2 2 0 012-2h10a2 2 0 012 2v8a2 2 0 01-2 2H5a2 2 0 01-2-2V8z" />
              </svg>
            </div>
            <p>Camera inactive</p>
            <span>Click below to start</span>
          </div>
        )}

        {countdown && (
          <div className="cam-countdown">
            <span>{countdown}</span>
          </div>
        )}

        {isStreaming && liveEmotion && (
          <div className="cam-live-badge">
            <span className="live-dot" />
            <span>{EMOTION_EMOJI[emotion]}</span>
            <span className="live-emotion">{emotion}</span>
            <span className="live-conf">{(liveEmotion.confidence * 100).toFixed(0)}%</span>
          </div>
        )}
      </div>

      {error && <div className="cam-error">{error}</div>}

      <div className="cam-controls">
        {!isStreaming ? (
          <button className="cam-btn cam-btn-primary" onClick={handleStart}>
            ▶ Start Camera
          </button>
        ) : (
          <>
            <button className="cam-btn cam-btn-stop" onClick={handleStop}>
              ■ Stop
            </button>
            <button
              className={`cam-btn cam-btn-match ${isAnalyzing ? 'loading' : ''}`}
              onClick={handleAnalyse}
              disabled={isAnalyzing}
            >
              {isAnalyzing ? '⏳ Analysing…' : '✦ Match My Mood'}
            </button>
          </>
        )}
      </div>
    </div>
  )
}
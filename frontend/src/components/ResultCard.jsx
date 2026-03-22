import React from 'react'
import EmotionMeter from './EmotionMeter'
import { useStore } from '../store'
import './ResultCard.css'

const EMOTION_EMOJI = {
  happy: '😄', sad: '😢', angry: '😠',
  fear: '😨', surprise: '😮', disgust: '🤢', neutral: '😐',
}

export default function ResultCard({ result }) {
  const { clearResult } = useStore()

  return (
    <div className="result-card" style={{ '--ec': result.color }}>
      <div className="result-glow" />

      {/* Header */}
      <div className="result-header">
        <div className="result-emotion-wrap">
          <div className="emotion-circle">
            <span className="emotion-big-emoji">{EMOTION_EMOJI[result.emotion]}</span>
          </div>
          <div>
            <div className="result-emotion-name">{result.emotion}</div>
            <div className="result-conf">{(result.confidence * 100).toFixed(1)}% confidence</div>
          </div>
        </div>
        {result.mock && <span className="mock-pill">MOCK</span>}
      </div>

      {/* Emotion bars */}
      <div className="result-section">
        <EmotionMeter scores={result.scores} />
      </div>

      {/* Track card */}
      <div className="result-section">
        <a
          href={`https://youtube.com/watch?v=${result.video?.id}`}
          target="_blank"
          rel="noopener noreferrer"
          className="track-card"
        >
          {result.video?.thumbnail && (
            <img src={result.video.thumbnail} alt={result.video.title} className="track-thumb" />
          )}
          <div className="track-info">
            <div className="track-title">{result.video?.title}</div>
            <div className="track-channel">{result.video?.channel}</div>
            <div className="track-open">Open on YouTube →</div>
          </div>
        </a>
      </div>

      {/* YouTube embed */}
      {result.video?.id && (
        <div className="result-section">
          <iframe
            width="100%"
            height="200"
            src={`https://www.youtube.com/embed/${result.video.id}`}
            title={result.video.title}
            frameBorder="0"
            allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture"
            allowFullScreen
            className="yt-embed"
          />
        </div>
      )}

      {/* Groq message */}
      <div className="result-section">
        <div className="groq-card">
          <div className="groq-label">✦ Why this track?</div>
          <p className="groq-text">{result.groq_message}</p>
        </div>
      </div>

      <div className="result-section">
        <button className="btn-again" onClick={clearResult}>
          ← Analyse again
        </button>
      </div>
    </div>
  )
}
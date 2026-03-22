import React from 'react'
import './EmotionMeter.css'

const EMOTION_COLORS = {
  happy: '#FFD93D', sad: '#6C9BCF', angry: '#FF4D4D',
  fear: '#9B59B6', surprise: '#FF8C42', disgust: '#27AE60', neutral: '#95A5A6',
}

const EMOTION_EMOJI = {
  happy: '😄', sad: '😢', angry: '😠',
  fear: '😨', surprise: '😮', disgust: '🤢', neutral: '😐',
}

export default function EmotionMeter({ scores }) {
  if (!scores) return null
  const sorted = Object.entries(scores).sort(([, a], [, b]) => b - a)

  return (
    <div className="emotion-meter">
      {sorted.map(([emotion, score]) => (
        <div key={emotion} className="meter-row">
          <span className="meter-label">
            {EMOTION_EMOJI[emotion]} {emotion}
          </span>
          <div className="meter-track">
            <div
              className="meter-fill"
              style={{
                width: `${score * 100}%`,
                background: EMOTION_COLORS[emotion],
              }}
            />
          </div>
          <span className="meter-pct">{(score * 100).toFixed(0)}%</span>
        </div>
      ))}
    </div>
  )
}

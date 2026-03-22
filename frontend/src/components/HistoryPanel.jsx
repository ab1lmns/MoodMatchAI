import React, { useEffect, useState } from 'react'
import { getSessions, deleteSession, getStats } from '../services/api'
import './HistoryPanel.css'

const EMOTION_EMOJI = {
  happy: '😄', sad: '😢', angry: '😠',
  fear: '😨', surprise: '😮', disgust: '🤢', neutral: '😐',
}

const EMOTION_COLORS = {
  happy: '#FFD93D', sad: '#6C9BCF', angry: '#FF4D4D',
  fear: '#9B59B6', surprise: '#FF8C42', disgust: '#27AE60', neutral: '#95A5A6',
}

function formatDate(iso) {
  return new Date(iso).toLocaleString('en-GB', {
    day: '2-digit', month: 'short', hour: '2-digit', minute: '2-digit',
  })
}

export default function HistoryPanel() {
  const [sessions, setSessions] = useState([])
  const [stats, setStats] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)

  const load = async () => {
    try {
      const [s, st] = await Promise.all([getSessions(), getStats()])
      setSessions(s)
      setStats(st)
    } catch (e) {
      setError('Failed to load history. Is the backend running?')
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => { load() }, [])

  const handleDelete = async (id) => {
    await deleteSession(id)
    setSessions((prev) => prev.filter((s) => s.session_id !== id))
  }

  if (loading) return <div className="history-loading">Loading…</div>
  if (error) return <div className="history-error">{error}</div>

  return (
    <div className="history-panel">
      {/* Stats bar */}
      {stats && stats.total > 0 && (
        <div className="stats-bar glass">
          <div className="stat">
            <div className="stat-val">{stats.total}</div>
            <div className="stat-label">Total sessions</div>
          </div>
          <div className="stat">
            <div className="stat-val">{EMOTION_EMOJI[stats.most_common]} {stats.most_common}</div>
            <div className="stat-label">Most common mood</div>
          </div>
          <div className="emotion-dots">
            {Object.entries(stats.emotions).map(([emotion, count]) => (
              <div
                key={emotion}
                className="emotion-dot"
                style={{ background: EMOTION_COLORS[emotion], '--count': count, '--total': stats.total }}
                title={`${emotion}: ${count}`}
              >
                <span>{EMOTION_EMOJI[emotion]}</span>
                <span className="dot-count">{count}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {sessions.length === 0 ? (
        <div className="history-empty glass">
          <p>🎵 No sessions yet. Start by analysing your mood!</p>
        </div>
      ) : (
        <div className="session-list">
          {sessions.map((s) => (
            <div
              key={s.session_id}
              className="session-item glass"
              style={{ '--emotion-color': EMOTION_COLORS[s.emotion] }}
            >
              <div className="session-left">
                <span className="session-emoji">{EMOTION_EMOJI[s.emotion]}</span>
                <div>
                  <div className="session-emotion">{s.emotion}</div>
                  <div className="session-date">{formatDate(s.created_at)}</div>
                </div>
              </div>
              <div className="session-center">
                {s.playlist_url ? (
                  <a href={s.playlist_url} target="_blank" rel="noopener noreferrer" className="session-playlist">
                    🎧 {s.playlist_name}
                  </a>
                ) : (
                  <span className="session-playlist muted">No playlist</span>
                )}
                {s.groq_message && (
                  <p className="session-msg">{s.groq_message.slice(0, 120)}…</p>
                )}
              </div>
              <button
                className="session-delete"
                onClick={() => handleDelete(s.session_id)}
                title="Delete"
              >
                ×
              </button>
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

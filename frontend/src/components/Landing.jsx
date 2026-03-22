import React from 'react'
import './Landing.css'

const STEPS = [
  { icon: '◈', title: 'Enable Camera', desc: 'Allow camera access — your face is never stored or sent anywhere.' },
  { icon: '◉', title: 'AI Reads Your Face', desc: 'EfficientNet-B0 analyses 7 emotions in real time at 1.5 FPS.' },
  { icon: '♫', title: 'Music Matched', desc: 'YouTube finds a playlist tuned to your exact emotional state.' },
  { icon: '✦', title: 'AI Explains Why', desc: 'Groq LLaMA 3 writes a personal note on the emotional-musical connection.' },
]

const TECH = [
  { label: 'Model', value: 'EfficientNet-B0' },
  { label: 'Dataset', value: 'FER2013 · 50k images' },
  { label: 'Accuracy', value: '71.5% val acc' },
  { label: 'Emotions', value: '7 classes' },
  { label: 'Backend', value: 'FastAPI · Python' },
  { label: 'AI Text', value: 'Groq LLaMA 3 70B' },
  { label: 'Music', value: 'YouTube Data API' },
  { label: 'DB', value: 'SQLite · SQLAlchemy' },
]

const EMOTIONS = [
  { emoji: '😄', label: 'Happy', color: '#FFD93D' },
  { emoji: '😢', label: 'Sad', color: '#6C9BCF' },
  { emoji: '😠', label: 'Angry', color: '#FF4D4D' },
  { emoji: '😨', label: 'Fear', color: '#9B59B6' },
  { emoji: '😮', label: 'Surprise', color: '#FF8C42' },
  { emoji: '🤢', label: 'Disgust', color: '#27AE60' },
  { emoji: '😐', label: 'Neutral', color: '#95A5A6' },
]

export default function Landing({ onEnter }) {
  return (
    <div className="landing">

      {/* Hero */}
      <section className="hero">
        <div className="hero-bg">
          <div className="orb orb-1" />
          <div className="orb orb-2" />
          <div className="orb orb-3" />
        </div>
        <div className="hero-content">
          <div className="hero-badge">
            <span className="badge-dot" />
            AI · Computer Vision · Music
          </div>
          <h1 className="hero-title">
            Your face.<br />
            Your music.<br />
            <span className="hero-accent">Matched instantly.</span>
          </h1>
          <p className="hero-sub">
            EfficientNet-B0 reads your emotions in real time and curates
            a YouTube playlist matched to exactly how you feel — explained by AI.
          </p>
          <div className="hero-actions">
            <button className="btn-enter" onClick={onEnter}>
              Try it now →
            </button>
            <a
              href="https://github.com"
              target="_blank"
              rel="noopener noreferrer"
              className="btn-github"
            >
              View on GitHub
            </a>
          </div>
          <div className="hero-emotions">
            {EMOTIONS.map(e => (
              <div key={e.label} className="hero-emotion" style={{ '--c': e.color }}>
                <span>{e.emoji}</span>
                <span className="emotion-lbl">{e.label}</span>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* How it works */}
      <section className="section">
        <div className="section-inner">
          <div className="section-tag">How it works</div>
          <h2 className="section-title">Four steps, zero effort</h2>
          <div className="steps-grid">
            {STEPS.map((s, i) => (
              <div key={i} className="step-card glass">
                <div className="step-num">0{i + 1}</div>
                <div className="step-icon">{s.icon}</div>
                <div className="step-title">{s.title}</div>
                <div className="step-desc">{s.desc}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Tech stack */}
      <section className="section section-dark">
        <div className="section-inner">
          <div className="section-tag">Under the hood</div>
          <h2 className="section-title">Built with real ML</h2>
          <div className="tech-grid">
            {TECH.map((t, i) => (
              <div key={i} className="tech-card glass">
                <div className="tech-label">{t.label}</div>
                <div className="tech-value">{t.value}</div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="section cta-section">
        <div className="section-inner cta-inner">
          <div className="orb orb-cta" />
          <h2 className="cta-title">Ready to hear your mood?</h2>
          <p className="cta-sub">No sign up. No data stored. Just open your camera.</p>
          <button className="btn-enter btn-enter-lg" onClick={onEnter}>
            Launch App →
          </button>
        </div>
      </section>

      {/* Footer */}
      <footer className="footer">
        <span>MoodMatch<span className="accent">AI</span></span>
        <span className="footer-sep">·</span>
        <span>Portfolio project — EfficientNet-B0 + FastAPI + React</span>
      </footer>
    </div>
  )
}
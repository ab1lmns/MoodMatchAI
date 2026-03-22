import { create } from 'zustand'

export const useStore = create((set) => ({
  // Camera / detection state
  isStreaming: false,
  isAnalyzing: false,
  result: null,        // last MoodMatchResponse
  liveEmotion: null,   // real-time emotion (polling)
  error: null,

  setStreaming: (v)     => set({ isStreaming: v }),
  setAnalyzing: (v)    => set({ isAnalyzing: v }),
  setResult: (r)       => set({ result: r, error: null }),
  setLiveEmotion: (e)  => set({ liveEmotion: e }),
  setError: (e)        => set({ error: e, isAnalyzing: false }),
  clearResult: ()      => set({ result: null, liveEmotion: null }),

  // History
  sessions: [],
  setSessions: (s)     => set({ sessions: s }),

  // UI
  activeTab: 'camera',
  setActiveTab: (t)    => set({ activeTab: t }),
}))

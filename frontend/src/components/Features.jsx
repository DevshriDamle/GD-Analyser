import React from 'react'

const features = [
  {
    title: 'AI-Powered Analysis',
    description: 'Advanced AI algorithms analyze speech patterns, relevance, and contributions in group discussions.',
    icon: '🤖',
  },
  {
    title: 'Speaker Diarization',
    description: 'Automatically identify and separate different speakers in audio recordings.',
    icon: '🎤',
  },
  {
    title: 'Comprehensive Reports',
    description: 'Generate detailed PDF reports for individual speakers and group summaries.',
    icon: '📊',
  },
  {
    title: 'Real-time Processing',
    description: 'Upload audio files and get instant analysis with progress tracking.',
    icon: '⚡',
  },
  {
    title: 'Performance Metrics',
    description: 'Evaluate clarity, teamwork, leadership, and domain depth with detailed scores.',
    icon: '📈',
  },
  {
    title: 'HR Insights',
    description: 'Get actionable recommendations for recruitment and team building.',
    icon: '👥',
  },
]

export default function Features() {
  return (
    <section className="py-16 bg-slate-50">
      <div className="mx-auto max-w-6xl px-4">
        <div className="text-center mb-12 animate-fade-in-up">
          <h2 className="text-3xl font-bold text-slate-800 mb-4">Powerful Features</h2>
          <p className="text-lg text-slate-600 max-w-2xl mx-auto">
            Discover how GD Analyzer revolutionizes group discussion evaluation with cutting-edge technology.
          </p>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-8">
          {features.map((feature, index) => (
            <div
              key={index}
              className={`bg-white rounded-lg shadow-md p-6 card-hover animate-fade-in-up`}
              style={{ animationDelay: `${index * 0.1}s` }}
            >
              <div className="text-4xl mb-4">{feature.icon}</div>
              <h3 className="text-xl font-semibold text-slate-800 mb-2">{feature.title}</h3>
              <p className="text-slate-600">{feature.description}</p>
            </div>
          ))}
        </div>
      </div>
    </section>
  )
}

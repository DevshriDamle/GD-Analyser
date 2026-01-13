import React from 'react'
import { useLocation } from 'react-router-dom'
import { reportUrl } from '../api'
import ScoreCard from '../components/ScoreCard.jsx'
import { BarChart, Bar, XAxis, YAxis, Tooltip, Legend, ResponsiveContainer } from 'recharts'

export default function DashboardPage() {
  const { state } = useLocation()
  const result = state?.result

  if (!result) return (
    <div className="text-center py-16">
      <p className="text-slate-600 text-lg">No data available. Please upload audio files first.</p>
      <a href="/" className="btn-primary inline-block mt-4">Go to Upload</a>
    </div>
  )

  const chartData = (result.analyses || []).map(a => ({
    speaker: a.speaker,
    relevance: a.analysis.scores?.relevance || a.analysis.relevance || 0,
    contribution: a.analysis.scores?.contribution || a.analysis.contribution || 0,
    clarity: a.analysis.scores?.clarity || 0,
    teamwork: a.analysis.scores?.teamwork || 0,
    leadership: a.analysis.scores?.leadership || 0,
    domain_depth: a.analysis.scores?.domain_depth || 0,
  }))

  return (
    <div className="space-y-12 py-8">
      <div className="text-center animate-fade-in-up">
        <h1 className="text-4xl font-bold text-slate-800 mb-4">Analysis Dashboard</h1>
        <p className="text-lg text-slate-600">Comprehensive insights from your group discussion analysis.</p>
      </div>

      <section className="grid grid-cols-1 gap-6 md:grid-cols-2 lg:grid-cols-3 animate-fade-in-up">
        {(result.analyses || []).map((a, index) => (
          <div key={a.speaker} className="card-hover" style={{ animationDelay: `${index * 0.1}s` }}>
            <ScoreCard title={a.speaker} analysis={a.analysis} />
          </div>
        ))}
      </section>

      <section className="grid grid-cols-1 gap-8 lg:grid-cols-2 animate-slide-in-left">
        <div className="bg-white rounded-lg shadow-md p-6 card-hover">
          <h2 className="text-2xl font-semibold text-slate-800 mb-4">Performance Scores</h2>
          <div className="h-80">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={chartData}>
                <XAxis dataKey="speaker" tick={{ fontSize: 12 }} />
                <YAxis domain={[0, 10]} tick={{ fontSize: 12 }} />
                <Tooltip
                  contentStyle={{
                    backgroundColor: '#f8fafc',
                    border: 'none',
                    borderRadius: '8px',
                    boxShadow: '0 4px 6px -1px rgba(0, 0, 0, 0.1)'
                  }}
                />
                <Legend />
                <Bar dataKey="relevance" fill="#2563eb" name="Relevance" radius={[2, 2, 0, 0]} />
                <Bar dataKey="contribution" fill="#10b981" name="Contribution" radius={[2, 2, 0, 0]} />
                <Bar dataKey="clarity" fill="#f59e0b" name="Clarity" radius={[2, 2, 0, 0]} />
                <Bar dataKey="teamwork" fill="#8b5cf6" name="Teamwork" radius={[2, 2, 0, 0]} />
                <Bar dataKey="leadership" fill="#ef4444" name="Leadership" radius={[2, 2, 0, 0]} />
                <Bar dataKey="domain_depth" fill="#06b6d4" name="Domain Depth" radius={[2, 2, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>

        <div className="bg-white rounded-lg shadow-md p-6 space-y-4 card-hover">
          <h2 className="text-2xl font-semibold text-slate-800">Group Summary</h2>
          <div className="space-y-3">
            <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700">Topic:</span>
              <span className="text-slate-600">{result.group?.topic || '—'}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700">Most Active:</span>
              <span className="text-slate-600">{result.group?.most_active || '—'}</span>
            </div>
            <div className="flex justify-between items-center p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700">Collaboration Score:</span>
              <span className="text-slate-600 font-semibold">{result.group?.collaboration_score ?? '—'}/10</span>
            </div>
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700 block mb-2">Key Themes:</span>
              <ul className="list-disc list-inside ml-2 space-y-1">
                {(result.group?.key_themes || []).map((theme, i) => (
                  <li key={i} className="text-sm text-slate-600">{theme}</li>
                ))}
              </ul>
            </div>
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700 block mb-2">Leadership:</span>
              <ul className="list-disc list-inside ml-2 space-y-1">
                {(result.group?.leadership || []).map((lead, i) => (
                  <li key={i} className="text-sm text-slate-600">{lead.speaker}: {lead.evidence?.join(', ')}</li>
                ))}
              </ul>
            </div>
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700 block mb-2">Subject Matter Experts:</span>
              <ul className="list-disc list-inside ml-2 space-y-1">
                {(result.group?.subject_matter_experts || []).map((expert, i) => (
                  <li key={i} className="text-sm text-slate-600">{expert.speaker} - {expert.area}</li>
                ))}
              </ul>
            </div>
            <div className="p-3 bg-emerald-50 rounded-lg border-l-4 border-emerald-400">
              <span className="font-medium text-emerald-800 block mb-2">HR Recommendations:</span>
              <ul className="list-disc list-inside ml-2 space-y-1">
                {(result.group?.hr_recommendations || []).map((rec, i) => (
                  <li key={i} className="text-sm text-emerald-700">{rec}</li>
                ))}
              </ul>
            </div>
            <div className="p-3 bg-slate-50 rounded-lg">
              <span className="font-medium text-slate-700 block mb-2">Summary:</span>
              <p className="text-sm text-slate-600">{result.group?.summary}</p>
            </div>
          </div>
        </div>
      </section>

      <section className="bg-white rounded-lg shadow-md p-6 animate-slide-in-right">
        <h2 className="text-2xl font-semibold text-slate-800 mb-6">Generated Reports</h2>
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {(result.analyses || []).map(a => (
            <div key={a.speaker} className="bg-slate-50 rounded-lg p-4 border border-slate-200 hover:border-blue-300 transition-colors">
              <h3 className="font-medium text-slate-800 mb-2">{a.speaker} Report</h3>
              <div className="flex space-x-2">
                <a
                  className="btn-accent flex-1 text-center text-sm py-2"
                  href={reportUrl(`report_${a.speaker}.pdf`)}
                  target="_blank"
                  rel="noreferrer"
                >
                  Download PDF
                </a>
              </div>
            </div>
          ))}
          <div className="bg-slate-50 rounded-lg p-4 border border-slate-200 hover:border-blue-300 transition-colors">
            <h3 className="font-medium text-slate-800 mb-2">Group Report</h3>
            <div className="flex space-x-2">
              <a
                className="btn-accent flex-1 text-center text-sm py-2"
                href={reportUrl('group_report.pdf')}
                target="_blank"
                rel="noreferrer"
              >
                Download PDF
              </a>
            </div>
          </div>
        </div>
      </section>
    </div>
  )
}

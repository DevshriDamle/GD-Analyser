import React from 'react'

export default function ScoreCard({ title, analysis }) {
  const scores = analysis.scores || analysis
  const speakingTime = analysis.speaking_time_sec || 0

  return (
    <div className="bg-white rounded-lg shadow-md p-6 border border-slate-200 hover:border-blue-300 transition-colors">
      <h3 className="text-xl font-semibold text-slate-800 mb-4 flex items-center">
        <span className="w-3 h-3 bg-blue-500 rounded-full mr-3"></span>
        {title}
      </h3>

      {/* Speaking Time */}
      <div className="mb-4 p-3 bg-blue-50 rounded-lg border-l-4 border-blue-400">
        <div className="flex justify-between items-center">
          <span className="font-medium text-blue-800">Speaking Time</span>
          <span className="text-blue-700 font-semibold">{Math.round(speakingTime)}s</span>
        </div>
      </div>

      {/* Scores */}
      <div className="mb-4">
        <h4 className="font-medium text-slate-700 mb-3">Performance Scores</h4>
        <div className="grid grid-cols-2 gap-3 text-sm">
          <div className="flex justify-between">
            <span className="text-slate-600">Relevance:</span>
            <span className="font-semibold text-slate-800">{scores.relevance ?? '—'}/10</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-600">Contribution:</span>
            <span className="font-semibold text-slate-800">{scores.contribution ?? '—'}/10</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-600">Clarity:</span>
            <span className="font-semibold text-slate-800">{scores.clarity ?? '—'}/10</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-600">Teamwork:</span>
            <span className="font-semibold text-slate-800">{scores.teamwork ?? '—'}/10</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-600">Leadership:</span>
            <span className="font-semibold text-slate-800">{scores.leadership ?? '—'}/10</span>
          </div>
          <div className="flex justify-between">
            <span className="text-slate-600">Domain Depth:</span>
            <span className="font-semibold text-slate-800">{scores.domain_depth ?? '—'}/10</span>
          </div>
        </div>
      </div>

      {/* Ideas Proposed */}
      {analysis.ideas_proposed && analysis.ideas_proposed.length > 0 && (
        <div className="mb-4">
          <h4 className="font-medium text-slate-700 mb-2">Ideas Proposed</h4>
          <ul className="text-sm space-y-1">
            {analysis.ideas_proposed.map((idea, i) => (
              <li key={i} className="text-slate-600 flex items-start">
                <span className="text-blue-500 mr-2">•</span>
                {idea}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Strengths */}
      {analysis.strengths && analysis.strengths.length > 0 && (
        <div className="mb-4">
          <h4 className="font-medium text-slate-700 mb-2">Strengths</h4>
          <ul className="text-sm space-y-1">
            {analysis.strengths.map((strength, i) => (
              <li key={i} className="text-emerald-700 flex items-start">
                <span className="text-emerald-500 mr-2">✓</span>
                {strength}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* Improvements */}
      {analysis.improvements && analysis.improvements.length > 0 && (
        <div className="mb-4">
          <h4 className="font-medium text-slate-700 mb-2">Areas for Improvement</h4>
          <ul className="text-sm space-y-1">
            {analysis.improvements.map((improvement, i) => (
              <li key={i} className="text-amber-700 flex items-start">
                <span className="text-amber-500 mr-2">⚠</span>
                {improvement}
              </li>
            ))}
          </ul>
        </div>
      )}

      {/* HR Recommendation */}
      {analysis.hr_recommendation && (
        <div className="mt-4 p-3 bg-emerald-50 rounded-lg border-l-4 border-emerald-400">
          <h4 className="font-medium text-emerald-800 mb-2">HR Recommendation</h4>
          <p className="text-sm text-emerald-700">{analysis.hr_recommendation}</p>
        </div>
      )}

      {/* Summary */}
      {analysis.summary && (
        <div className="mt-4 p-3 bg-slate-50 rounded-lg">
          <h4 className="font-medium text-slate-700 mb-2">Summary</h4>
          <p className="text-sm text-slate-600">{analysis.summary}</p>
        </div>
      )}
    </div>
  )
}

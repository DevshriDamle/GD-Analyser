import React from 'react'

export default function ProgressBar({ progress = 0 }) {
  return (
    <div className="w-full rounded bg-gray-200">
      <div
        className="h-2 rounded bg-blue-600 transition-all"
        style={{ width: `${Math.min(100, Math.max(0, progress))}%` }}
      />
    </div>
  )
}

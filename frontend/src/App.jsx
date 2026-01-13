import React from 'react'
import { Routes, Route, Link } from 'react-router-dom'
import UploadPage from './pages/UploadPage.jsx'
import DashboardPage from './pages/DashboardPage.jsx'

export default function App() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-purple-50 to-pink-50 text-slate-800">
      <nav className="bg-gradient-to-r from-blue-800 to-blue-900 shadow-lg">
        <div className="mx-auto max-w-6xl px-4 py-4 flex items-center justify-between">
          <Link to="/" className="text-white font-bold text-xl flex items-center space-x-2">
            <span className="text-2xl">🎙️</span>
            <span>GD Analyzer</span>
          </Link>
          <div className="space-x-6">
            <Link to="/" className="text-white hover:text-blue-200 transition-colors duration-200 font-medium">Upload</Link>
            <Link to="/dashboard" className="text-white hover:text-blue-200 transition-colors duration-200 font-medium">Dashboard</Link>
          </div>
        </div>
      </nav>
      <main className="mx-auto max-w-6xl p-4">
        <Routes>
          <Route path="/" element={<UploadPage />} />
          <Route path="/dashboard" element={<DashboardPage />} />
        </Routes>
      </main>
    </div>
  )
}

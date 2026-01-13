import React, { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { uploadAudio, processAudio } from '../api'
import FileUploader from '../components/FileUploader.jsx'
import ProgressBar from '../components/ProgressBar.jsx'
import Features from '../components/Features.jsx'

export default function UploadPage() {
  const [selectedFiles, setSelectedFiles] = useState([])
  const [topic, setTopic] = useState('Effects of Social Media on Youth')
  const [expectedSpeakers, setExpectedSpeakers] = useState(2)
  const [uploading, setUploading] = useState(false)
  const [processing, setProcessing] = useState(false)
  const [error, setError] = useState('')
  const navigate = useNavigate()

  const onUpload = async () => {
    try {
      setError('')
      setUploading(true)
      const res = await uploadAudio(selectedFiles)
      setUploading(false)
      setProcessing(true)
      const result = await processAudio(res.files, topic, expectedSpeakers)
      setProcessing(false)
      navigate('/dashboard', { state: { result } })
    } catch (e) {
      console.error(e)
      setUploading(false)
      setProcessing(false)
      const msg = e?.response?.data?.detail || e?.message || 'Upload or processing failed'
      setError(String(msg))
    }
  }

  return (
    <>
      <Features />
      <div className="py-16 bg-white">
        <div className="mx-auto max-w-4xl px-4">
          <div className="text-center mb-12 animate-fade-in-up">
            <h1 className="text-4xl font-bold text-slate-800 mb-4">Upload Group Discussion Audio</h1>
            <p className="text-lg text-slate-600">Get comprehensive analysis of your group discussions with AI-powered insights.</p>
          </div>
          <div className="bg-slate-50 rounded-lg shadow-md p-8 animate-slide-in-left">
            <div className="grid grid-cols-1 gap-6 md:grid-cols-2 mb-8">
              <label className="block">
                <span className="text-sm font-semibold text-slate-700 mb-2 block">GD Topic</span>
                <input
                  className="w-full rounded-lg border-slate-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500 transition-colors"
                  value={topic}
                  onChange={e => setTopic(e.target.value)}
                  placeholder="Enter topic"
                />
              </label>
              <label className="block">
                <span className="text-sm font-semibold text-slate-700 mb-2 block">Expected Speakers</span>
                <input
                  type="number"
                  min="1"
                  max="8"
                  className="w-full rounded-lg border-slate-300 px-4 py-3 focus:border-blue-500 focus:ring-blue-500 transition-colors"
                  value={expectedSpeakers}
                  onChange={e => setExpectedSpeakers(parseInt(e.target.value) || 2)}
                  placeholder="Number of speakers"
                />
              </label>
            </div>
            <div className="mb-8 animate-slide-in-right">
              <FileUploader onFilesSelected={setSelectedFiles} />
            </div>
            {(uploading || processing) && (
              <div className="mb-6 animate-fade-in-up">
                <ProgressBar progress={uploading ? 35 : 90} />
                <p className="text-sm text-slate-600 mt-2">{uploading ? 'Uploading files…' : 'Processing (transcribe, analyze, reports)…'}</p>
              </div>
            )}
            {error && (
              <div className="mb-6 rounded-lg border border-red-300 bg-red-50 p-4 text-sm text-red-800 animate-fade-in-up">
                {error}
              </div>
            )}
            <div className="text-center">
              <button
                className="btn-primary disabled:opacity-50 disabled:cursor-not-allowed px-8 py-3 text-lg"
                disabled={!selectedFiles.length || uploading || processing}
                onClick={onUpload}
              >
                Start Analysis
              </button>
            </div>
          </div>
        </div>
      </div>
    </>
  )
}

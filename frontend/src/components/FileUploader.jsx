import React from 'react'

export default function FileUploader({ onFilesSelected }) {
  const onChange = e => {
    const files = Array.from(e.target.files || [])
    onFilesSelected(files)
  }
  return (
    <div className="rounded border bg-white p-4">
      <label className="block text-sm font-medium mb-1">Audio Files</label>
      <input type="file" accept="audio/*,.wav,.mp3" multiple onChange={onChange} />
      <p className="mt-1 text-xs text-gray-500">You can upload one mixed file or separate files per speaker.</p>
    </div>
  )
}

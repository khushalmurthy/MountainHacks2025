import React, { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { uploadVideo, getVideoStatus } from '../services/api'
import './VideoUpload.css'

function VideoUpload({ onModelCreated }) {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [jobId, setJobId] = useState(null)
  const [status, setStatus] = useState(null)
  const [progress, setProgress] = useState(0)
  const [stage, setStage] = useState(null)
  const [error, setError] = useState(null)

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'video/*': ['.mp4', '.mov', '.avi', '.mkv']
    },
    onDrop: (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        setFile(acceptedFiles[0])
        setError(null)
      }
    }
  })

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a video file')
      return
    }

    setUploading(true)
    setError(null)
    setStatus('Uploading video...')

    try {
      const result = await uploadVideo(file)
      setJobId(result.job_id)
      setStatus('Video uploaded. Processing...')
      
      // Poll for status
      pollStatus(result.job_id)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload video')
      setUploading(false)
      setStatus(null)
    }
  }

  const pollStatus = async (jobId) => {
    const interval = setInterval(async () => {
      try {
        const status = await getVideoStatus(jobId)
        
        if (status.status === 'completed') {
          clearInterval(interval)
          setStatus('Processing complete!')
          setProgress(100)
          setStage('completed')
          setUploading(false)
          if (onModelCreated) {
            onModelCreated(jobId)
          }
        } else {
          // Update progress information
          if (status.progress !== undefined) {
            setProgress(status.progress)
          }
          if (status.stage) {
            setStage(status.stage)
          }
          if (status.message) {
            setStatus(status.message)
          } else {
            setStatus('Processing...')
          }
        }
      } catch (err) {
        clearInterval(interval)
        setError('Failed to check status')
        setUploading(false)
      }
    }, 2000) // Poll every 2 seconds for faster updates

    // Stop polling after 5 minutes
    setTimeout(() => {
      clearInterval(interval)
      if (uploading) {
        setError('Processing is taking longer than expected. Please check back later.')
        setUploading(false)
      }
    }, 300000)
  }

  return (
    <div className="card">
      <h2>Upload Video for 3D Body Reconstruction</h2>
      
      <div 
        {...getRootProps()} 
        className={`dropzone ${isDragActive ? 'active' : ''}`}
      >
        <input {...getInputProps()} />
        {file ? (
          <div className="file-info">
            <p>Selected: {file.name}</p>
            <p className="file-size">{(file.size / (1024 * 1024)).toFixed(2)} MB</p>
          </div>
        ) : (
          <div className="dropzone-content">
            <p>Drag & drop a video file here, or click to select</p>
            <p className="dropzone-hint">Supported formats: MP4, MOV, AVI, MKV</p>
          </div>
        )}
      </div>

      {file && !uploading && (
        <button 
          className="button" 
          onClick={handleUpload}
          style={{ marginTop: '1rem', width: '100%' }}
        >
          Upload and Process Video
        </button>
      )}

      {status && (
        <div className="progress-container">
          <div className={`status ${uploading ? 'processing' : 'success'}`}>
            {uploading && <span className="loading" style={{ marginRight: '0.5rem' }}></span>}
            <div>
              <strong>{status}</strong>
              {stage && stage !== 'unknown' && (
                <span className="stage-badge"> • {stage.replace('_', ' ')}</span>
              )}
            </div>
          </div>
          {uploading && progress > 0 && (
            <div className="progress-bar-container">
              <div className="progress-bar">
                <div 
                  className="progress-bar-fill" 
                  style={{ width: `${progress}%` }}
                ></div>
              </div>
              <div className="progress-text">{progress}%</div>
            </div>
          )}
        </div>
      )}

      {error && (
        <div className="status error">
          {error}
        </div>
      )}

      {jobId && status === 'Processing complete!' && (
        <div style={{ marginTop: '1rem' }}>
          <p>Model ID: <strong>{jobId}</strong></p>
          <p style={{ marginTop: '0.5rem', color: '#666' }}>
            You can now view your 3D model, try on clothing, and get size recommendations!
          </p>
        </div>
      )}
    </div>
  )
}

export default VideoUpload


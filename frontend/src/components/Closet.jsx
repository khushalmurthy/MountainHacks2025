import React, { useState, useEffect } from 'react'
import { useDropzone } from 'react-dropzone'
import { uploadClothing, listClothing, tryOnClothing } from '../services/api'
import './Closet.css'

function Closet({ modelId }) {
  const [clothingItems, setClothingItems] = useState([])
  const [uploading, setUploading] = useState(false)
  const [selectedClothing, setSelectedClothing] = useState(null)
  const [tryingOn, setTryingOn] = useState(false)
  const [status, setStatus] = useState(null)
  const [error, setError] = useState(null)
  const [clothingType, setClothingType] = useState('shirt')
  const [clothingName, setClothingName] = useState('')

  useEffect(() => {
    loadClothing()
  }, [])

  const loadClothing = async () => {
    try {
      const data = await listClothing()
      setClothingItems(data.clothing_items || [])
    } catch (err) {
      setError('Failed to load clothing items')
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: {
      'image/*': ['.jpg', '.jpeg', '.png', '.webp']
    },
    onDrop: async (acceptedFiles) => {
      if (acceptedFiles.length > 0) {
        await handleUpload(acceptedFiles[0])
      }
    }
  })

  const handleUpload = async (file) => {
    setUploading(true)
    setError(null)
    setStatus('Uploading clothing...')

    try {
      await uploadClothing(file, clothingType, clothingName || file.name)
      setStatus('Clothing uploaded successfully!')
      await loadClothing()
      setClothingName('')
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to upload clothing')
    } finally {
      setUploading(false)
      setTimeout(() => setStatus(null), 3000)
    }
  }

  const handleTryOn = async (clothingId) => {
    if (!modelId) {
      setError('Please upload a video first to create a 3D model')
      return
    }

    setTryingOn(true)
    setError(null)
    setStatus('Applying clothing to model...')

    try {
      const result = await tryOnClothing(modelId, clothingId)
      setStatus('Clothing applied successfully!')
      setSelectedClothing(clothingId)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to try on clothing')
    } finally {
      setTryingOn(false)
      setTimeout(() => setStatus(null), 3000)
    }
  }

  return (
    <div>
      <div className="card">
        <h2>Upload Clothing to Closet</h2>
        
        <div className="upload-form">
          <div>
            <label>Clothing Type:</label>
            <select 
              className="input" 
              value={clothingType}
              onChange={(e) => setClothingType(e.target.value)}
            >
              <option value="shirt">Shirt</option>
              <option value="pants">Pants</option>
              <option value="dress">Dress</option>
              <option value="top">Top</option>
              <option value="bottom">Bottom</option>
            </select>
          </div>

          <div>
            <label>Name (optional):</label>
            <input
              type="text"
              className="input"
              value={clothingName}
              onChange={(e) => setClothingName(e.target.value)}
              placeholder="e.g., Blue Denim Shirt"
            />
          </div>
        </div>

        <div 
          {...getRootProps()} 
          className={`dropzone ${isDragActive ? 'active' : ''}`}
        >
          <input {...getInputProps()} />
          <div className="dropzone-content">
            <p>Drag & drop a clothing image here, or click to select</p>
            <p className="dropzone-hint">Supported formats: JPG, PNG, WEBP</p>
          </div>
        </div>

        {status && (
          <div className={`status ${uploading ? 'processing' : 'success'}`}>
            {uploading && <span className="loading" style={{ marginRight: '0.5rem' }}></span>}
            {status}
          </div>
        )}

        {error && (
          <div className="status error">{error}</div>
        )}
      </div>

      <div className="card">
        <h2>Your Closet</h2>
        
        {clothingItems.length === 0 ? (
          <p style={{ color: '#666', textAlign: 'center', padding: '2rem' }}>
            No clothing items yet. Upload some clothing to get started!
          </p>
        ) : (
          <div className="clothing-grid">
            {clothingItems.map((item) => (
              <div key={item.clothing_id} className="clothing-item">
                <div className="clothing-image">
                  <div className="clothing-placeholder">
                    <p>{item.filename}</p>
                  </div>
                </div>
                <div className="clothing-info">
                  <p><strong>{item.filename}</strong></p>
                  {modelId && (
                    <button
                      className="button"
                      onClick={() => handleTryOn(item.clothing_id)}
                      disabled={tryingOn}
                      style={{ width: '100%', marginTop: '0.5rem' }}
                    >
                      {tryingOn ? 'Applying...' : 'Try On'}
                    </button>
                  )}
                  {!modelId && (
                    <p style={{ fontSize: '0.9rem', color: '#666', marginTop: '0.5rem' }}>
                      Upload a video first to try on
                    </p>
                  )}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  )
}

export default Closet


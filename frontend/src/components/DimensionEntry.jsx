import React, { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { createModelFromDimensions, compareBrands, getAvailableBrands, getDimensionProgress } from '../services/api'
import './DimensionEntry.css'

function DimensionEntry({ onModelCreated }) {
  const navigate = useNavigate()
  const [dimensions, setDimensions] = useState({
    height: '',
    chest: '',
    waist: '',
    hips: '',
    shoulder_width: '',
    inseam: '',
    arm_length: ''
  })
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState(null)
  const [modelId, setModelId] = useState(null)
  const [comparisonResults, setComparisonResults] = useState(null)
  const [brands, setBrands] = useState([])
  const [selectedBrand, setSelectedBrand] = useState('')
  const [progress, setProgress] = useState(0)
  const [stage, setStage] = useState(null)
  const [statusMessage, setStatusMessage] = useState(null)

  React.useEffect(() => {
    loadBrands()
  }, [])

  const loadBrands = async () => {
    try {
      const response = await getAvailableBrands()
      setBrands(response.brands || [])
    } catch (err) {
      console.error('Error loading brands:', err)
    }
  }

  const pollProgress = (jobId) => {
    // Poll immediately first time
    const checkProgress = async () => {
      try {
        const status = await getDimensionProgress(jobId)
        
        if (status.status === 'completed') {
          setProgress(100)
          setStage('completed')
          setStatusMessage('Model created successfully!')
          setLoading(false)
          
          // Compare with brands after model is created
          try {
            const comparison = await compareBrands(
              {
                height: dimensions.height,
                chest: dimensions.chest || null,
                waist: dimensions.waist || null,
                hips: dimensions.hips || null,
                shoulder_width: dimensions.shoulder_width || null,
                inseam: dimensions.inseam || null,
                arm_length: dimensions.arm_length || null
              },
              selectedBrand || null
            )
            setComparisonResults(comparison)
          } catch (err) {
            console.error('Error comparing brands:', err)
          }
          
          if (onModelCreated) {
            onModelCreated(jobId)
          }
          return true // Signal to stop polling
        } else if (status.status === 'processing') {
          // Update progress
          if (status.progress !== undefined) {
            setProgress(status.progress)
          }
          if (status.stage) {
            setStage(status.stage)
          }
          if (status.message) {
            setStatusMessage(status.message)
          }
          return false // Continue polling
        } else if (status.status === 'error') {
          setError(status.message || 'Error creating model')
          setLoading(false)
          setStatusMessage(null)
          return true // Signal to stop polling
        } else if (status.status === 'not_found') {
          // Progress not found yet, keep waiting
          setStatusMessage('Initializing model creation...')
          setProgress(5)
          return false // Continue polling
        }
        return false // Continue polling
      } catch (err) {
        console.error('Error checking progress:', err)
        // Don't stop polling on error, just log it
        return false
      }
    }
    
    // Check immediately
    checkProgress()
    
    // Then poll every 500ms for faster updates
    const interval = setInterval(async () => {
      const shouldStop = await checkProgress()
      if (shouldStop) {
        clearInterval(interval)
      }
    }, 500) // Poll every 500ms for faster updates

    // Stop polling after 2 minutes
    setTimeout(() => {
      clearInterval(interval)
      if (loading) {
        setError('Model creation is taking longer than expected. Please check back later.')
        setLoading(false)
      }
    }, 120000)
  }

  const handleInputChange = (e) => {
    const { name, value } = e.target
    setDimensions(prev => ({
      ...prev,
      [name]: value ? parseFloat(value) : ''
    }))
  }

  const handleSubmit = async (e) => {
    e.preventDefault()
    setError(null)
    setLoading(true)
    setProgress(0)
    setStage('initializing')
    setStatusMessage('Starting model creation...')

    try {
      // Validate required fields
      if (!dimensions.height) {
        throw new Error('Height is required')
      }

      // Create model from dimensions
      const result = await createModelFromDimensions({
        height: dimensions.height,
        chest: dimensions.chest || null,
        waist: dimensions.waist || null,
        hips: dimensions.hips || null,
        shoulder_width: dimensions.shoulder_width || null,
        inseam: dimensions.inseam || null,
        arm_length: dimensions.arm_length || null
      })

      setModelId(result.job_id)
      
      // Start polling for progress immediately
      pollProgress(result.job_id)

      // Brand comparison will happen after model is created (in pollProgress)
    } catch (err) {
      console.error('Error creating model:', err)
      let errorMessage = 'Failed to create model'
      
      if (err.response) {
        // Server responded with error
        errorMessage = err.response.data?.detail || err.response.data?.message || errorMessage
      } else if (err.request) {
        // Request was made but no response received
        errorMessage = 'Network error: Could not connect to server. Make sure the backend is running on http://localhost:8000'
      } else {
        // Something else happened
        errorMessage = err.message || errorMessage
      }
      
      setError(errorMessage)
      setLoading(false)
      setStatusMessage(null)
      setProgress(0)
      setStage(null)
    }
  }

  return (
    <div className="dimension-entry">
      <div className="card">
        <h2>Enter Your Dimensions</h2>
        <p className="subtitle">Create a 3D model from your measurements</p>

        <form onSubmit={handleSubmit} className="dimension-form">
          <div className="form-group">
            <label htmlFor="height">
              Height (cm) <span className="required">*</span>
            </label>
            <input
              type="number"
              id="height"
              name="height"
              value={dimensions.height}
              onChange={handleInputChange}
              placeholder="e.g., 175"
              required
              min="100"
              max="250"
              step="0.1"
            />
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="chest">Chest (cm)</label>
              <input
                type="number"
                id="chest"
                name="chest"
                value={dimensions.chest}
                onChange={handleInputChange}
                placeholder="e.g., 100"
                min="50"
                max="200"
                step="0.1"
              />
            </div>

            <div className="form-group">
              <label htmlFor="waist">Waist (cm)</label>
              <input
                type="number"
                id="waist"
                name="waist"
                value={dimensions.waist}
                onChange={handleInputChange}
                placeholder="e.g., 85"
                min="50"
                max="200"
                step="0.1"
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="hips">Hips (cm)</label>
              <input
                type="number"
                id="hips"
                name="hips"
                value={dimensions.hips}
                onChange={handleInputChange}
                placeholder="e.g., 95"
                min="50"
                max="200"
                step="0.1"
              />
            </div>

            <div className="form-group">
              <label htmlFor="shoulder_width">Shoulder Width (cm)</label>
              <input
                type="number"
                id="shoulder_width"
                name="shoulder_width"
                value={dimensions.shoulder_width}
                onChange={handleInputChange}
                placeholder="e.g., 45"
                min="30"
                max="80"
                step="0.1"
              />
            </div>
          </div>

          <div className="form-row">
            <div className="form-group">
              <label htmlFor="inseam">Inseam (cm)</label>
              <input
                type="number"
                id="inseam"
                name="inseam"
                value={dimensions.inseam}
                onChange={handleInputChange}
                placeholder="e.g., 80"
                min="50"
                max="120"
                step="0.1"
              />
            </div>

            <div className="form-group">
              <label htmlFor="arm_length">Arm Length (cm)</label>
              <input
                type="number"
                id="arm_length"
                name="arm_length"
                value={dimensions.arm_length}
                onChange={handleInputChange}
                placeholder="e.g., 60"
                min="40"
                max="100"
                step="0.1"
              />
            </div>
          </div>

          <div className="form-group">
            <label htmlFor="brand">Compare with Brand (Optional)</label>
            <select
              id="brand"
              value={selectedBrand}
              onChange={(e) => setSelectedBrand(e.target.value)}
            >
              <option value="">All Brands</option>
              {brands.map(brand => (
                <option key={brand} value={brand}>
                  {brand.charAt(0).toUpperCase() + brand.slice(1)}
                </option>
              ))}
            </select>
          </div>

          {error && (
            <div className="status error">{error}</div>
          )}

          {loading && (
            <div className="progress-container">
              <div className="status processing">
                <span className="loading" style={{ marginRight: '0.5rem' }}></span>
                <div>
                  <strong>{statusMessage || 'Creating model...'}</strong>
                  {stage && stage !== 'unknown' && stage !== 'initializing' && (
                    <span className="stage-badge"> • {stage.replace(/_/g, ' ')}</span>
                  )}
                </div>
              </div>
              <div className="progress-bar-container">
                <div className="progress-bar">
                  <div 
                    className="progress-bar-fill" 
                    style={{ width: `${Math.max(progress, 5)}%` }}
                  ></div>
                </div>
                <div className="progress-text">{Math.max(progress, 5)}%</div>
              </div>
            </div>
          )}

          <button
            type="submit"
            className="button primary"
            disabled={loading || !dimensions.height}
          >
            {loading ? 'Creating Model...' : 'Create 3D Model'}
          </button>
        </form>

        {modelId && (
          <div className="success-message">
            <p>✅ Model created successfully!</p>
            <p>Model ID: {modelId}</p>
            <div style={{ marginTop: '1rem', display: 'flex', gap: '1rem' }}>
              <button
                className="button primary"
                onClick={() => {
                  if (onModelCreated) {
                    onModelCreated(modelId)
                  }
                  navigate(`/model/${modelId}`)
                }}
              >
                View 3D Model
              </button>
            </div>
          </div>
        )}

        {comparisonResults && comparisonResults.fit_scores && (
          <div className="comparison-results">
            <h3>Brand Fit Scores</h3>
            <div className="fit-scores">
              {Object.entries(comparisonResults.fit_scores).map(([brand, data]) => (
                <div key={brand} className="fit-score-card">
                  <h4>{brand.charAt(0).toUpperCase() + brand.slice(1)}</h4>
                  {data.best_size && (
                    <>
                      <p className="best-size">Best Size: {data.best_size.toUpperCase()}</p>
                      <p className="fit-score">
                        Fit Score: <strong>{data.best_fit_score.toFixed(1)}%</strong>
                      </p>
                      {data.sizes && data.sizes[data.best_size] && (
                        <p className="fit-quality">
                          {data.sizes[data.best_size].fit_quality}
                        </p>
                      )}
                    </>
                  )}
                </div>
              ))}
            </div>

            {comparisonResults.recommendations && comparisonResults.recommendations.length > 0 && (
              <div className="recommendations">
                <h3>Top Recommendations</h3>
                <ul>
                  {comparisonResults.recommendations.slice(0, 5).map((rec, idx) => (
                    <li key={idx}>
                      <strong>{rec.brand}</strong> - Size {rec.size.toUpperCase()}
                      {' '}(Fit Score: {rec.fit_score.toFixed(1)}% - {rec.fit_quality})
                    </li>
                  ))}
                </ul>
              </div>
            )}
          </div>
        )}
      </div>
    </div>
  )
}

export default DimensionEntry


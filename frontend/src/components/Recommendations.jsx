import React, { useState, useEffect } from 'react'
import { getRecommendations, getSizeChart } from '../services/api'
import './Recommendations.css'

function Recommendations({ modelId }) {
  const [recommendations, setRecommendations] = useState(null)
  const [sizeChart, setSizeChart] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [selectedType, setSelectedType] = useState(null)

  useEffect(() => {
    if (!modelId) {
      setError('Please upload a video first to create a 3D model')
      setLoading(false)
      return
    }

    loadRecommendations()
  }, [modelId])

  const loadRecommendations = async () => {
    try {
      setLoading(true)
      const [recs, chart] = await Promise.all([
        getRecommendations(modelId),
        getSizeChart(modelId)
      ])
      setRecommendations(recs)
      setSizeChart(chart)
    } catch (err) {
      setError(err.response?.data?.detail || 'Failed to load recommendations')
    } finally {
      setLoading(false)
    }
  }

  if (loading) {
    return (
      <div className="card">
        <div className="loading-container">
          <div className="loading"></div>
          <p>Loading recommendations...</p>
        </div>
      </div>
    )
  }

  if (error) {
    return (
      <div className="card">
        <div className="status error">{error}</div>
      </div>
    )
  }

  const clothingTypes = recommendations?.recommendations ? Object.keys(recommendations.recommendations) : []

  return (
    <div>
      <div className="card">
        <h2>Size Recommendations</h2>
        
        {recommendations?.body_dimensions && (
          <div className="dimensions-section">
            <h3>Your Body Measurements</h3>
            <div className="dimensions-grid">
              {Object.entries(recommendations.body_dimensions).map(([key, value]) => (
                <div key={key} className="dimension-item">
                  <span className="dimension-label">{key.replace('_', ' ').toUpperCase()}</span>
                  <span className="dimension-value">{value?.toFixed(1)} cm</span>
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="recommendations-section">
          <h3>Recommended Sizes</h3>
          
          <div className="clothing-type-tabs">
            {clothingTypes.map((type) => (
              <button
                key={type}
                className={`type-tab ${selectedType === type ? 'active' : ''}`}
                onClick={() => setSelectedType(type)}
              >
                {type.charAt(0).toUpperCase() + type.slice(1)}
              </button>
            ))}
          </div>

          {selectedType && recommendations?.recommendations[selectedType] && (
            <div className="recommendation-details">
              <div className="recommended-size">
                <h4>Recommended Size: {recommendations.recommendations[selectedType].recommended_size}</h4>
                <p>Fit Score: {(recommendations.recommendations[selectedType].fit_score * 100).toFixed(0)}%</p>
              </div>

              {recommendations.recommendations[selectedType].alternative_sizes?.length > 0 && (
                <div className="alternatives">
                  <p><strong>Alternative Sizes:</strong> {recommendations.recommendations[selectedType].alternative_sizes.join(', ')}</p>
                </div>
              )}

              {recommendations.recommendations[selectedType].measurement_comparison && (
                <div className="comparison">
                  <h4>Measurement Comparison</h4>
                  <table>
                    <thead>
                      <tr>
                        <th>Measurement</th>
                        <th>Your Size</th>
                        <th>Size Chart</th>
                        <th>Difference</th>
                        <th>Fit</th>
                      </tr>
                    </thead>
                    <tbody>
                      {Object.entries(recommendations.recommendations[selectedType].measurement_comparison).map(([key, value]) => (
                        <tr key={key}>
                          <td>{key}</td>
                          <td>{value.body_measurement?.toFixed(1)} cm</td>
                          <td>{value.size_measurement?.toFixed(1)} cm</td>
                          <td>{value.difference > 0 ? '+' : ''}{value.difference?.toFixed(1)} cm</td>
                          <td>
                            <span className={`fit-badge ${value.fit_status}`}>
                              {value.fit_status.replace('_', ' ')}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </div>
          )}

          {!selectedType && clothingTypes.length > 0 && (
            <p style={{ textAlign: 'center', color: '#666', padding: '2rem' }}>
              Select a clothing type above to see size recommendations
            </p>
          )}
        </div>
      </div>

      {sizeChart && (
        <div className="card">
          <h2>Complete Size Chart</h2>
          <div className="size-chart">
            {Object.entries(sizeChart.recommended_sizes || {}).map(([type, data]) => (
              <div key={type} className="size-chart-item">
                <h4>{type.charAt(0).toUpperCase() + type.slice(1)}</h4>
                <p>Recommended: <strong>{data.recommended_size}</strong></p>
                <p>Fit Score: {(data.fit_score * 100).toFixed(0)}%</p>
              </div>
            ))}
          </div>
        </div>
      )}
    </div>
  )
}

export default Recommendations


import React, { useState } from 'react'
import { BrowserRouter as Router, Routes, Route, Link, useParams } from 'react-router-dom'
import VideoUpload from './components/VideoUpload'
import ModelViewer from './components/ModelViewer'
import Closet from './components/Closet'
import Recommendations from './components/Recommendations'
import DimensionEntry from './components/DimensionEntry'
import './App.css'

// Wrapper component to handle URL parameter for modelId
function ModelViewerWrapper({ currentModelId }) {
  const { modelId: urlModelId } = useParams()
  const modelId = urlModelId || currentModelId
  return <ModelViewer modelId={modelId} />
}

function App() {
  const [currentModelId, setCurrentModelId] = useState(null)

  return (
    <Router>
      <div className="app">
        <nav className="navbar">
          <div className="nav-container">
            <h1 className="logo">3D Body Reconstruction</h1>
            <div className="nav-links">
              <Link to="/">Upload Video</Link>
              <Link to="/dimensions">Enter Dimensions</Link>
              {currentModelId && (
                <>
                  <Link to="/model">View Model</Link>
                  <Link to="/closet">Closet</Link>
                  <Link to="/recommendations">Recommendations</Link>
                </>
              )}
            </div>
          </div>
        </nav>

        <main className="main-content">
          <Routes>
            <Route 
              path="/" 
              element={<VideoUpload onModelCreated={setCurrentModelId} />} 
            />
            <Route 
              path="/dimensions" 
              element={<DimensionEntry onModelCreated={setCurrentModelId} />} 
            />
            <Route 
              path="/model/:modelId?" 
              element={<ModelViewerWrapper currentModelId={currentModelId} />} 
            />
            <Route path="/closet" element={<Closet modelId={currentModelId} />} />
            <Route 
              path="/recommendations" 
              element={<Recommendations modelId={currentModelId} />} 
            />
          </Routes>
        </main>
      </div>
    </Router>
  )
}

export default App


import React, { useState, useEffect, Suspense, useRef } from 'react'
import { Canvas, useFrame } from '@react-three/fiber'
import { OrbitControls, PerspectiveCamera, Environment } from '@react-three/drei'
import * as THREE from 'three'
import { OBJLoader } from 'three/examples/jsm/loaders/OBJLoader.js'
import { getModelInfo, getBodyDimensions, getModel } from '../services/api'
import './ModelViewer.css'

// Component to load and display OBJ model
function OBJModel({ url }) {
  const [model, setModel] = useState(null)
  const groupRef = useRef()

  useEffect(() => {
    const loader = new OBJLoader()
    loader.load(
      url,
      (object) => {
        // Traverse the loaded object and set materials
        object.traverse((child) => {
          if (child.isMesh) {
            // Crash test dummy styling - light grey with flat shading
            child.material = new THREE.MeshStandardMaterial({ 
              color: '#c0c0c0', // Light grey crash test dummy color
              flatShading: true, // Show polygonal facets
              roughness: 0.8,
              metalness: 0.0
            })
            child.castShadow = true
            child.receiveShadow = true
          }
        })
        setModel(object)
      },
      (progress) => {
        // Progress callback
        console.log('Loading progress:', progress)
      },
      (error) => {
        console.error('Error loading OBJ:', error)
        // Fallback: try to parse as text
        fetch(url)
          .then(res => res.text())
          .then(text => {
            const lines = text.split('\n')
            const vertices = []
            const faces = []
            
            lines.forEach(line => {
              const parts = line.trim().split(/\s+/)
              if (parts[0] === 'v' && parts.length >= 4) {
                vertices.push(
                  parseFloat(parts[1]),
                  parseFloat(parts[2]),
                  parseFloat(parts[3])
                )
              } else if (parts[0] === 'f' && parts.length >= 4) {
                const face = []
                for (let i = 1; i < parts.length; i++) {
                  const index = parseInt(parts[i].split('/')[0]) - 1
                  if (!isNaN(index)) face.push(index)
                }
                if (face.length >= 3) {
                  for (let i = 1; i < face.length - 1; i++) {
                    faces.push(face[0], face[i], face[i + 1])
                  }
                }
              }
            })

            if (vertices.length > 0) {
              const bufferGeometry = new THREE.BufferGeometry()
              bufferGeometry.setAttribute('position', new THREE.Float32BufferAttribute(vertices, 3))
              
              if (faces.length > 0) {
                bufferGeometry.setIndex(faces)
              }
              
              bufferGeometry.computeVertexNormals()
              
              const mesh = new THREE.Mesh(
                bufferGeometry,
                new THREE.MeshStandardMaterial({ 
                  color: '#c0c0c0', // Light grey crash test dummy color
                  flatShading: true, // Show polygonal facets
                  roughness: 0.8,
                  metalness: 0.0
                })
              )
              setModel(mesh)
            }
          })
          .catch(err => console.error('Failed to load model:', err))
      }
    )
  }, [url])

  if (!model) {
    return (
      <mesh>
        <boxGeometry args={[1, 2, 0.5]} />
        <meshStandardMaterial color="#999" wireframe />
      </mesh>
    )
  }

  return <primitive object={model} ref={groupRef} />
}

function ModelViewer({ modelId }) {
  const [modelInfo, setModelInfo] = useState(null)
  const [dimensions, setDimensions] = useState(null)
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState(null)
  const [modelUrl, setModelUrl] = useState(null)

  useEffect(() => {
    if (!modelId) {
      setError('No model ID provided')
      setLoading(false)
      return
    }

    const loadModelData = async () => {
      try {
        // Set model URL for 3D viewer
        setModelUrl(`http://localhost:8000/api/v1/model/${modelId}`)
        
        // Try to load model info first
        try {
          const info = await getModelInfo(modelId)
          setModelInfo(info.info)
        } catch (err) {
          console.error('Error loading model info:', err)
          // Continue even if info fails
        }
        
        // Try to load dimensions
        try {
          const dims = await getBodyDimensions(modelId)
          setDimensions(dims.dimensions)
        } catch (err) {
          console.error('Error loading dimensions:', err)
          // Continue even if dimensions fail
        }
        
        // If both failed, show error
        if (!modelInfo && !dimensions) {
          setError('Model file exists but could not be parsed. You can still download the model file.')
        }
      } catch (err) {
        console.error('Error loading model:', err)
        setError(err?.response?.data?.detail || 'Failed to load model. The model file may still be available for download.')
      } finally {
        setLoading(false)
      }
    }

    loadModelData()
  }, [modelId])

  if (loading) {
    return (
      <div className="card">
        <div className="loading-container">
          <div className="loading"></div>
          <p>Loading model...</p>
        </div>
      </div>
    )
  }

  if (error && !modelInfo && !dimensions) {
    return (
      <div className="card">
        <div className="status error">{error}</div>
        {modelId && (
          <div style={{ marginTop: '1rem' }}>
            <p>You can still download the model file:</p>
            <a 
              href={`http://localhost:8000/api/v1/model/${modelId}`}
              target="_blank"
              rel="noopener noreferrer"
              className="button"
              style={{ display: 'inline-block', marginTop: '0.5rem', textDecoration: 'none' }}
            >
              Download Model (OBJ)
            </a>
          </div>
        )}
      </div>
    )
  }

  return (
    <div className="card">
      <h2>3D Body Model Viewer</h2>
      
      <div className="model-container">
        <div className="model-viewer">
          <Canvas camera={{ position: [0, 2, 5], fov: 50 }}>
            <Suspense fallback={null}>
              <color attach="background" args={['#282828']} />
              <ambientLight intensity={0.5} />
              <directionalLight position={[10, 10, 5]} intensity={0.8} />
              <directionalLight position={[-10, -10, -5]} intensity={0.3} />
              <pointLight position={[0, 10, 0]} intensity={0.4} />
              <OrbitControls 
                enableDamping 
                dampingFactor={0.05}
                minDistance={1}
                maxDistance={20}
                enablePan={true}
                enableZoom={true}
                enableRotate={true}
                target={[0, 1, 0]}
                autoRotate={false}
              />
              {modelUrl ? (
                <OBJModel url={modelUrl} />
              ) : (
                <mesh position={[0, 1, 0]}>
                  <boxGeometry args={[1, 2, 0.5]} />
                  <meshStandardMaterial color="#c0c0c0" flatShading={true} />
                </mesh>
              )}
            </Suspense>
          </Canvas>
        </div>

        <div className="model-info-panel">
          <h3>Model Information</h3>
          {modelInfo && (
            <div className="info-section">
              <p><strong>Vertices:</strong> {modelInfo.num_vertices?.toLocaleString()}</p>
              <p><strong>Triangles:</strong> {modelInfo.num_triangles?.toLocaleString()}</p>
              {modelInfo.bounding_box && (
                <div>
                  <p><strong>Size:</strong></p>
                  <ul>
                    <li>Width: {modelInfo.bounding_box.size[0]?.toFixed(2)}</li>
                    <li>Height: {modelInfo.bounding_box.size[1]?.toFixed(2)}</li>
                    <li>Depth: {modelInfo.bounding_box.size[2]?.toFixed(2)}</li>
                  </ul>
                </div>
              )}
            </div>
          )}

          <h3 style={{ marginTop: '2rem' }}>Body Dimensions</h3>
          {dimensions && (
            <div className="info-section">
              {Object.entries(dimensions).map(([key, value]) => (
                <p key={key}>
                  <strong>{key.replace('_', ' ').toUpperCase()}:</strong> {value?.toFixed(2)} cm
                </p>
              ))}
            </div>
          )}

          <div className="note">
            <p><strong>3D Viewer Controls:</strong></p>
            <ul style={{ marginTop: '0.5rem', paddingLeft: '1.5rem', fontSize: '0.9rem' }}>
              <li><strong>Rotate:</strong> Left-click and drag</li>
              <li><strong>Zoom:</strong> Scroll wheel or pinch gesture</li>
              <li><strong>Pan:</strong> Right-click and drag (or middle mouse button)</li>
              <li><strong>Reset:</strong> Double-click to reset view</li>
            </ul>
            <a 
              href={`http://localhost:8000/api/v1/model/${modelId}`}
              target="_blank"
              rel="noopener noreferrer"
              className="button"
              style={{ display: 'inline-block', marginTop: '1rem', textDecoration: 'none' }}
            >
              Download Model (OBJ)
            </a>
          </div>
        </div>
      </div>
    </div>
  )
}

export default ModelViewer


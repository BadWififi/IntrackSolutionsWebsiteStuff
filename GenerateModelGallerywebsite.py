import os
import json
from pathlib import Path

class ModelGalleryGenerator:
    def __init__(self, models_directory, server_url="http://localhost:8000"):
        self.models_directory = Path(models_directory)
        self.server_url = server_url.rstrip('/')
        self.supported_formats = {'.obj', '.gltf', '.glb', '.fbx', '.dae', '.3ds', '.ply'}
        
    def scan_models(self):
        """Scan directory for 3D model files"""
        models = []
        
        if not self.models_directory.exists():
            print(f"Directory {self.models_directory} does not exist!")
            return models
            
        for file_path in self.models_directory.rglob('*'):
            if file_path.is_file() and file_path.suffix.lower() in self.supported_formats:
                # Get relative path from models directory
                relative_path = file_path.relative_to(self.models_directory)
                
                model_info = {
                    'name': file_path.stem,
                    'filename': file_path.name,
                    'path': str(relative_path),
                    'url': f"{self.server_url}/{str(relative_path)}",
                    'format': file_path.suffix.lower(),
                    'size': file_path.stat().st_size
                }
                models.append(model_info)
                
        return sorted(models, key=lambda x: x['name'])
    
    def generate_html(self, models, output_file='model_gallery.html'):
        """Generate HTML file to display 3D models"""
        
        html_content = f'''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D Model Gallery</title>
    <script type="importmap">
    {{
        "imports": {{
            "three": "https://unpkg.com/three@0.158.0/build/three.module.js",
            "three/addons/": "https://unpkg.com/three@0.158.0/examples/jsm/"
        }}
    }}
    </script>
    <style>
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
        }}
        
        .container {{
            max-width: 1200px;
            margin: 0 auto;
        }}
        
        h1 {{
            text-align: center;
            color: white;
            margin-bottom: 30px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
        }}
        
        .models-grid {{
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(350px, 1fr));
            gap: 20px;
            margin-bottom: 20px;
        }}
        
        .model-card {{
            background: white;
            border-radius: 15px;
            box-shadow: 0 8px 25px rgba(0,0,0,0.15);
            overflow: hidden;
            transition: transform 0.3s ease, box-shadow 0.3s ease;
        }}
        
        .model-card:hover {{
            transform: translateY(-5px);
            box-shadow: 0 15px 35px rgba(0,0,0,0.2);
        }}
        
        .model-viewer {{
            width: 100%;
            height: 300px;
            background: #f0f0f0;
            position: relative;
            overflow: hidden;
        }}
        
        .model-info {{
            padding: 20px;
        }}
        
        .model-name {{
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            margin-bottom: 8px;
        }}
        
        .model-details {{
            font-size: 0.9em;
            color: #666;
            line-height: 1.4;
        }}
        
        .format-badge {{
            display: inline-block;
            padding: 4px 8px;
            background: #667eea;
            color: white;
            border-radius: 4px;
            font-size: 0.8em;
            font-weight: bold;
            text-transform: uppercase;
            margin-right: 8px;
        }}
        
        .loading {{
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: #666;
        }}
        
        .error {{
            display: flex;
            align-items: center;
            justify-content: center;
            height: 100%;
            color: #d32f2f;
            text-align: center;
            padding: 20px;
        }}
        
        .stats {{
            text-align: center;
            color: white;
            margin-bottom: 20px;
            font-size: 1.1em;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>🎯 3D Model Gallery</h1>
        <div class="stats">Found {len(models)} models</div>
        
        <div class="models-grid">'''

        # Generate model cards
        for i, model in enumerate(models):
            size_mb = model['size'] / (1024 * 1024)
            html_content += f'''
            <div class="model-card">
                <div class="model-viewer" id="viewer-{i}">
                    <div class="loading">Loading 3D model...</div>
                </div>
                <div class="model-info">
                    <div class="model-name">{model['name']}</div>
                    <div class="model-details">
                        <span class="format-badge">{model['format'][1:]}</span>
                        <strong>File:</strong> {model['filename']}<br>
                        <strong>Size:</strong> {size_mb:.2f} MB<br>
                        <strong>URL:</strong> <a href="{model['url']}" target="_blank">{model['url']}</a>
                    </div>
                </div>
            </div>'''

        # JavaScript for 3D rendering
        html_content += '''
        </div>
    </div>

    <script type="module">
        import * as THREE from 'three';
        import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
        import { OBJLoader } from 'three/addons/loaders/OBJLoader.js';
        import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
        import { FBXLoader } from 'three/addons/loaders/FBXLoader.js';

        const models = ''' + json.dumps(models, indent=8) + ''';

        function createViewer(containerId, modelUrl, format) {
            const container = document.getElementById(containerId);
            const width = container.clientWidth;
            const height = container.clientHeight;

            // Scene setup
            const scene = new THREE.Scene();
            scene.background = new THREE.Color(0xf0f0f0);

            // Camera
            const camera = new THREE.PerspectiveCamera(75, width / height, 0.1, 1000);
            camera.position.set(5, 5, 5);

            // Renderer
            const renderer = new THREE.WebGLRenderer({ antialias: true });
            renderer.setSize(width, height);
            renderer.shadowMap.enabled = true;
            renderer.shadowMap.type = THREE.PCFSoftShadowMap;
            
            // Clear loading message and add renderer
            container.innerHTML = '';
            container.appendChild(renderer.domElement);

            // Controls
            const controls = new OrbitControls(camera, renderer.domElement);
            controls.enableDamping = true;
            controls.dampingFactor = 0.05;

            // Lighting
            const ambientLight = new THREE.AmbientLight(0x404040, 0.6);
            scene.add(ambientLight);

            const directionalLight = new THREE.DirectionalLight(0xffffff, 0.8);
            directionalLight.position.set(10, 10, 5);
            directionalLight.castShadow = true;
            scene.add(directionalLight);

            // Load model based on format
            let loader;
            switch(format) {
                case '.obj':
                    loader = new OBJLoader();
                    break;
                case '.gltf':
                case '.glb':
                    loader = new GLTFLoader();
                    break;
                case '.fbx':
                    loader = new FBXLoader();
                    break;
                default:
                    showError(container, `Format ${format} not yet supported in viewer`);
                    return;
            }

            loader.load(
                modelUrl,
                function(object) {
                    let model;
                    if (format === '.gltf' || format === '.glb') {
                        model = object.scene;
                    } else {
                        model = object;
                    }

                    // Center and scale model
                    const box = new THREE.Box3().setFromObject(model);
                    const center = box.getCenter(new THREE.Vector3());
                    const size = box.getSize(new THREE.Vector3());
                    const maxDim = Math.max(size.x, size.y, size.z);
                    const scale = 3 / maxDim;

                    model.position.sub(center);
                    model.scale.setScalar(scale);
                    
                    scene.add(model);

                    // Animation loop
                    function animate() {
                        requestAnimationFrame(animate);
                        controls.update();
                        renderer.render(scene, camera);
                    }
                    animate();
                },
                function(progress) {
                    // Progress callback
                    console.log('Loading progress:', progress);
                },
                function(error) {
                    console.error('Error loading model:', error);
                    showError(container, `Failed to load model: ${error.message || 'Unknown error'}`);
                }
            );

            // Handle window resize
            function handleResize() {
                const newWidth = container.clientWidth;
                const newHeight = container.clientHeight;
                camera.aspect = newWidth / newHeight;
                camera.updateProjectionMatrix();
                renderer.setSize(newWidth, newHeight);
            }
            
            window.addEventListener('resize', handleResize);
        }

        function showError(container, message) {
            container.innerHTML = `<div class="error">${message}</div>`;
        }

        // Initialize all viewers
        models.forEach((model, index) => {
            const containerId = `viewer-${index}`;
            try {
                createViewer(containerId, model.url, model.format);
            } catch (error) {
                console.error(`Error creating viewer for ${model.name}:`, error);
                showError(document.getElementById(containerId), `Error: ${error.message}`);
            }
        });
    </script>
</body>
</html>'''

        # Write HTML file
        with open(output_file, 'w', encoding='utf-8') as f:
            f.write(html_content)
            
        print(f"Generated {output_file} with {len(models)} models")
        return output_file

def main():
    # Configuration
    MODELS_DIR = "GlbModels"  # Change this to your models directory
    SERVER_URL = "http://localhost:9000"  # Change this to your server URL
    OUTPUT_FILE = "model_gallery.html"
    
    # Create generator
    generator = ModelGalleryGenerator(MODELS_DIR, SERVER_URL)
    
    # Scan for models
    print(f"Scanning for 3D models in: {MODELS_DIR}")
    models = generator.scan_models()
    
    if not models:
        print("No 3D model files found!")
        print(f"Supported formats: {', '.join(generator.supported_formats)}")
        return
    
    print(f"Found {len(models)} models:")
    for model in models:
        size_mb = model['size'] / (1024 * 1024)
        print(f"  - {model['name']} ({model['format']}, {size_mb:.2f} MB)")
    
    # Generate HTML
    print(f"\nGenerating HTML gallery...")
    output_file = generator.generate_html(models, OUTPUT_FILE)
    
    print(f"\n✅ Gallery generated successfully!")
    print(f"📁 Output file: {output_file}")
    print(f"🌐 Open in browser: file://{os.path.abspath(output_file)}")
    print(f"\n⚠️  Make sure your web server is running and serving files from: {MODELS_DIR}")
    print(f"   Example: python -m http.server 8000")

if __name__ == "__main__":
    main()
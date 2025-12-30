let video = null;
let stream = null;
let isStreaming = false;

const videoElement = document.getElementById('video');
const canvas = document.getElementById('canvas');
const overlay = document.getElementById('overlay');
const startBtn = document.getElementById('startBtn');
const stopBtn = document.getElementById('stopBtn');
const captureBtn = document.getElementById('captureBtn');
const statusDiv = document.getElementById('status');
const resultDiv = document.getElementById('recognitionResult');

// Initialize
document.addEventListener('DOMContentLoaded', () => {
    startBtn.addEventListener('click', startCamera);
    stopBtn.addEventListener('click', stopCamera);
    captureBtn.addEventListener('click', captureAndRecognize);
});

async function startCamera() {
    try {
        stream = await navigator.mediaDevices.getUserMedia({ 
            video: { 
                facingMode: 'user',
                width: { ideal: 640 },
                height: { ideal: 480 }
            } 
        });
        
        videoElement.srcObject = stream;
        isStreaming = true;
        
        startBtn.disabled = true;
        stopBtn.disabled = false;
        captureBtn.disabled = false;
        
        updateStatus('Camera started. Position your face in front of the camera.', 'info');
        resultDiv.innerHTML = '';
        overlay.className = 'overlay';
        
    } catch (error) {
        console.error('Error accessing camera:', error);
        updateStatus('Error: Could not access camera. Please check permissions.', 'error');
        resultDiv.className = 'result-box error';
        resultDiv.innerHTML = `<strong>Error:</strong> ${error.message}`;
    }
}

function stopCamera() {
    if (stream) {
        stream.getTracks().forEach(track => track.stop());
        stream = null;
    }
    
    videoElement.srcObject = null;
    isStreaming = false;
    
    startBtn.disabled = false;
    stopBtn.disabled = true;
    captureBtn.disabled = true;
    
    updateStatus('Camera stopped.', 'info');
    resultDiv.innerHTML = '';
    overlay.className = 'overlay';
}

async function captureAndRecognize() {
    if (!isStreaming) {
        updateStatus('Please start the camera first.', 'error');
        return;
    }
    
    // Show detecting state
    overlay.className = 'overlay detecting';
    updateStatus('Detecting face...', 'info');
    captureBtn.disabled = true;
    
    try {
        // Capture frame from video
        const context = canvas.getContext('2d');
        canvas.width = videoElement.videoWidth;
        canvas.height = videoElement.videoHeight;
        
        // Flip horizontally to match video display
        context.translate(canvas.width, 0);
        context.scale(-1, 1);
        context.drawImage(videoElement, 0, 0);
        
        // Convert to base64
        const imageData = canvas.toDataURL('image/jpeg', 0.8);
        
        // Send to backend
        const response = await fetch('/api/recognize', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                image: imageData,
                threshold: 70.0
            })
        });
        
        const result = await response.json();
        
        // Display result
        displayResult(result);
        
        // Success feedback
        if (result.success && result.attendance_marked) {
            // Show success message
        }
        
    } catch (error) {
        console.error('Error recognizing face:', error);
        overlay.className = 'overlay error';
        updateStatus('Error during recognition.', 'error');
        resultDiv.className = 'result-box error';
        resultDiv.innerHTML = `<strong>Error:</strong> ${error.message}`;
    } finally {
        captureBtn.disabled = false;
    }
}

function displayResult(result) {
    if (result.error) {
        overlay.className = 'overlay error';
        updateStatus('Recognition failed.', 'error');
        resultDiv.className = 'result-box error';
        resultDiv.innerHTML = `<strong>Error:</strong> ${result.error}`;
        return;
    }
    
    if (!result.face_detected) {
        overlay.className = 'overlay error';
        updateStatus('No face detected. Please position your face in front of the camera.', 'error');
        resultDiv.className = 'result-box error';
        resultDiv.innerHTML = '<strong>No Face Detected</strong><br>Please ensure your face is clearly visible.';
        return;
    }
    
    if (result.success) {
        overlay.className = 'overlay recognized';
        updateStatus('Face recognized!', 'success');
        resultDiv.className = 'result-box success';
        
        let html = `<strong>✅ ${result.name}</strong><br>`;
        html += `<small>Confidence: ${result.confidence.toFixed(1)}</small><br>`;
        
        if (result.attendance_marked) {
            html += `<p style="margin-top: 10px; color: #155724;"><strong>${result.message}</strong></p>`;
        } else {
            html += `<p style="margin-top: 10px; color: #856404;"><strong>${result.message}</strong></p>`;
        }
        
        resultDiv.innerHTML = html;
    } else {
        overlay.className = 'overlay error';
        updateStatus('Face not recognized.', 'error');
        resultDiv.className = 'result-box error';
        resultDiv.innerHTML = `<strong>Unknown Person</strong><br>Confidence: ${result.confidence.toFixed(1)}<br><small>Please ensure you are registered in the system.</small>`;
    }
}

function updateStatus(message, type = 'info') {
    statusDiv.textContent = message;
}


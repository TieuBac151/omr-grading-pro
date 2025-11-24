const { spawn } = require('child_process');
const path = require('path');

console.log('🚀 Starting OMR Grading Pro...');

// Start backend
console.log('📡 Starting backend server...');
const backend = spawn('python', ['../backend/run.py'], {
  cwd: path.join(__dirname, '../backend'),
  stdio: 'inherit',
  shell: true
});

// Wait a bit for backend to start, then start frontend
setTimeout(() => {
  console.log('🎨 Starting React development server...');
  const frontend = spawn('npm', ['start'], {
    cwd: __dirname,
    stdio: 'inherit',
    shell: true
  });
  
  // Start Electron after React is ready
  setTimeout(() => {
    console.log('💻 Starting Electron app...');
    const electron = spawn('npm', ['run', 'electron-dev'], {
      cwd: __dirname,
      stdio: 'inherit',
      shell: true
    });
  }, 10000); // Wait 10 seconds for React to start
}, 3000); // Wait 3 seconds for backend to start
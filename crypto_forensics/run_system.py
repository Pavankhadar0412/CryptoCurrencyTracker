"""
System Startup Script
Convenient script to start both FastAPI backend and Streamlit dashboard
"""

import subprocess
import sys
import time
import signal
import os
from pathlib import Path

def start_backend():
    """Start FastAPI backend server"""
    print("🚀 Starting FastAPI backend...")
    try:
        # Start uvicorn server
        process = subprocess.Popen([
            sys.executable, "-m", "uvicorn", 
            "app:app", 
            "--host", "0.0.0.0", 
            "--port", "8000",
            "--reload"
        ], cwd=Path(__file__).parent)
        return process
    except Exception as e:
        print(f"❌ Error starting backend: {e}")
        return None

def start_dashboard():
    """Start Streamlit dashboard"""
    print("📊 Starting Streamlit dashboard...")
    try:
        # Start streamlit server
        process = subprocess.Popen([
            sys.executable, "-m", "streamlit", "run", 
            "dashboard.py",
            "--server.port", "8501",
            "--server.address", "0.0.0.0"
        ], cwd=Path(__file__).parent)
        return process
    except Exception as e:
        print(f"❌ Error starting dashboard: {e}")
        return None

def check_requirements():
    """Check if required packages are installed"""
    print("🔍 Checking requirements...")
    try:
        import fastapi
        import streamlit
        import requests
        import pandas
        import numpy
        import networkx
        import sklearn
        import plotly
        import sqlalchemy
        print("✅ All required packages are installed")
        return True
    except ImportError as e:
        print(f"❌ Missing package: {e}")
        print("📦 Please install requirements: pip install -r requirements.txt")
        return False

def check_env_file():
    """Check if .env file exists"""
    env_file = Path(__file__).parent / ".env"
    if not env_file.exists():
        print("⚠️  .env file not found. Using default configuration.")
        print("📝 Create .env file from .env.example for API keys:")
        print("   cp .env.example .env")
        return False
    else:
        print("✅ .env file found")
        return True

def main():
    """Main startup function"""
    print("🔍 Cryptocurrency Forensic Investigation System")
    print("=" * 50)
    
    # Check requirements
    if not check_requirements():
        sys.exit(1)
    
    # Check environment file
    check_env_file()
    
    # Start processes
    processes = []
    
    try:
        # Start backend
        backend_process = start_backend()
        if backend_process:
            processes.append(backend_process)
            print("✅ Backend started on http://localhost:8000")
            time.sleep(3)  # Wait for backend to start
        
        # Start dashboard
        dashboard_process = start_dashboard()
        if dashboard_process:
            processes.append(dashboard_process)
            print("✅ Dashboard started on http://localhost:8501")
        
        if not processes:
            print("❌ Failed to start any services")
            sys.exit(1)
        
        print("\n🎉 System is running!")
        print("📊 Dashboard: http://localhost:8501")
        print("🔧 API Docs: http://localhost:8000/docs")
        print("\n⏹️  Press Ctrl+C to stop all services")
        
        # Wait for processes
        try:
            while True:
                time.sleep(1)
                # Check if any process has died
                for i, process in enumerate(processes):
                    if process.poll() is not None:
                        print(f"⚠️  Process {i+1} has stopped")
                        processes.pop(i)
                        break
                if not processes:
                    print("❌ All services have stopped")
                    break
        except KeyboardInterrupt:
            print("\n⏹️  Stopping services...")
            
    except KeyboardInterrupt:
        print("\n⏹️  Interrupted by user")
    
    finally:
        # Terminate all processes
        for process in processes:
            try:
                process.terminate()
                process.wait(timeout=5)
            except subprocess.TimeoutExpired:
                process.kill()
            except:
                pass
        
        print("✅ All services stopped")

if __name__ == "__main__":
    main()

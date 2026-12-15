"""
DeepQShield - Backend Server Entrypoint
Starts Uvicorn ASGI server on http://127.0.0.1:8000
"""

import uvicorn
import os
import sys

# Ensure project root is in sys.path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

if __name__ == "__main__":
    print("==========================================================================")
    print("  DEEPQSHIELD AI FORENSICS & POST-QUANTUM CRYPTOGRAPHIC EVIDENCE PLATFORM")
    print("==========================================================================")
    print("  API Service starting on: http://127.0.0.1:8000")
    print("  API Documentation:       http://127.0.0.1:8000/docs")
    print("==========================================================================")
    uvicorn.run(
        "backend.app.main:app",
        host="127.0.0.1",
        port=8000,
        reload=False,
        log_level="info"
    )

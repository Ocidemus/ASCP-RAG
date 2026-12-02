"""
ASCP-RAG Final — Quick-Run Script
===================================
Convenience wrapper that runs `main.py` from the project root.
Usage:  python run.py
"""
import os, sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ascp_rag_final.main import main
main()

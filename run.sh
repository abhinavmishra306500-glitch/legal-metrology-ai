#!/bin/bash
# Legal Metrology AI - Start Script
# This script kills any existing instance and starts fresh

echo "🔍 Checking for existing processes on port 5001..."
lsof -ti :5001 | xargs kill -9 2>/dev/null && echo "✅ Cleared port 5001" || echo "ℹ️  Port was already free"

sleep 1

echo "🚀 Starting Legal Metrology AI..."
echo "🌐 Access at: http://localhost:5001/"
echo "--------------------------------------------"

# Run using miniconda's python3 (which has all dependencies)
/Users/abhi/miniconda3/bin/python3 app.py

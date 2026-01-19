#!/usr/bin/env python3
"""
Convenience script to run the Energetski izračun hiše application.
"""

import os
import sys

def main():
    """Run the Flask application."""
    # Add current directory to Python path
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

    # Import and run the server
    from server import app

    port = int(os.environ.get('PORT', 8000))
    debug = os.environ.get('DEBUG', 'False').lower() == 'true'

    print(f"Starting BuildingEnergyCalculator on port {port}")
    print(f"Debug mode: {debug}")
    print(f"Open your browser to http://localhost:{port}")

    app.run(host='0.0.0.0', port=port, debug=debug)

if __name__ == '__main__':
    main()
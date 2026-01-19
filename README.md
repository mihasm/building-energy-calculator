# Building Energy Calculator

A web application for calculating thermal losses in buildings using standard building physics formulas. Available as both a web application and a native desktop GUI application.

## Features

- Building and room management
- Material database with thermal properties
- Transmission and ventilation heat loss calculations
- Energy consumption and cost estimation
- Weather data integration (replaceable with your own data)

## Installation

Requires Python 3.7+ and pip.

1. Clone the repository and install dependencies:
   ```bash
   git clone https://github.com/yourusername/energetski-izracun-hise.git
   cd energetski-izracun-hise
   pip3 install -r requirements.txt
   ```

   **Note:** The desktop GUI version requires PyQt5 and PyQtWebEngine.

2. Run the application:

   **Web version (browser):**
   ```bash
   python3 server.py
   ```
   Then open `http://localhost:8000` in your browser.

   **Desktop GUI version:**
   ```bash
   python3 gui.py
   ```
   This opens a native desktop application with the web interface embedded.

## Usage

1. Create a building project
2. Define rooms with thermal properties
3. Add building elements (walls, floors, roofs, windows) with materials
4. Calculate thermal losses and energy consumption

### Materials

Browse the material database organized by type, or add custom materials with thermal conductivity values.

### Weather Data

The included `weather_data.xlsx` contains example weather data from Cerklje, Slovenia with hourly temperatures. **Replace this file with your own local weather data** to get accurate calculations for your location. The file should contain temperature readings for the heating season.

## Files

- `server.py`: Main Flask application
- `objects.py`: Business logic and data models
- `templates/`: HTML templates
- `static/`: CSS, JS, images
- `materials.xlsx`: Building materials database
- `weather_data.xlsx`: Weather data
- `requirements.txt`: Python dependencies

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

For educational and professional use. Calculations based on standard engineering principles. Verify results with qualified professionals for actual projects.
# Building Energy Calculator

A web application for calculating thermal losses in buildings using standard building physics formulas.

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
   pip install -r requirements.txt
   ```

2. Run the application:
   ```bash
   python server.py
   ```

3. Open `http://localhost:8000` in your browser.

For development: `pip install -e .`

## Usage

1. Create a building project
2. Define rooms with thermal properties
3. Add building elements (walls, floors, roofs, windows) with materials
4. Calculate thermal losses and energy consumption

### Materials

Browse the material database organized by type, or add custom materials with thermal conductivity values.

### Weather Data

The included `file.xlsx` contains example weather data from Cerklje, Slovenia with hourly temperatures. **Replace this file with your own local weather data** to get accurate calculations for your location. The file should contain temperature readings for the heating season.

## Configuration

Set environment variables:
- `PORT`: Server port (default: 8000)
- `DEBUG`: Enable debug mode (default: False)

## Files

- `server.py`: Main Flask application
- `objects.py`: Business logic and data models
- `templates/`: HTML templates
- `static/`: CSS, JS, images
- `materiali.xlsx`: Building materials database
- `file.xlsx`: **Replace with your local weather data** (example data included)
- `requirements.txt`: Python dependencies

## Calculations

Uses standard building physics formulas:

- Transmission losses: H_T = A × U × f × ΔT
- Ventilation losses: H_V = 0.34 × n × V × ΔT
- Total losses: H_total = (H_T + H_V) × f_correction

Where:
- A: surface area [m²]
- U: thermal transmittance [W/m²K]
- f: correction factor
- ΔT: temperature difference [K]
- n: air exchange rate [h⁻¹]
- V: room volume [m³]

## Contributing

Contributions welcome. Create a virtual environment, install with `pip install -e .`, and run tests with `pytest`.

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Disclaimer

For educational and professional use. Calculations based on standard engineering principles. Verify results with qualified professionals for actual projects.
"""
Setup script for BuildingEnergyCalculator - Building Energy Calculation Tool
"""

from setuptools import setup, find_packages
import os

# Read the contents of README file
this_directory = os.path.abspath(os.path.dirname(__file__))
try:
    with open(os.path.join(this_directory, 'README.md'), encoding='utf-8') as f:
        long_description = f.read()
except FileNotFoundError:
    long_description = 'Building energy calculation tool'

setup(
    name="building-energy-calculator",
    version="0.1.0",
    author="Building Energy Calculator Team",
    description="A web application for calculating thermal losses in buildings",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/energetski-izracun-hise",
    packages=find_packages(),
    include_package_data=True,
    classifiers=[
        "Development Status :: 3 - Alpha",
        "Intended Audience :: Science/Research",
        "License :: OSI Approved :: MIT License",
        "Operating System :: OS Independent",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.7",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Topic :: Scientific/Engineering :: Physics",
    ],
    python_requires=">=3.7",
    install_requires=[
        "flask>=2.0.0",
        "openpyxl>=3.0.0",
        "matplotlib>=3.0.0",
        "numpy>=1.20.0",
    ],
    extras_require={
        "dev": [
            "pytest>=6.0",
            "pytest-cov",
            "flake8",
            "black",
        ],
    },
    entry_points={
        "console_scripts": [
            "building-energy-calculator=server:main",
        ],
    },
    package_data={
        '': ['templates/*.html', 'static/*', '*.xlsx'],
    },
)
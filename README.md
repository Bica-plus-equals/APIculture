# APIculture 🐝

**Exploring satellite intelligence and deep learning for data-informed beekeeping.**

APIculture is an early-stage agritech project investigating how geospatial data, vegetation forecasting and interactive mapping could support decisions about hive placement and seasonal forage availability.

The long-term goal is to help beekeepers assess landscapes, anticipate vegetation changes and plan operations using accessible environmental intelligence.

> **Project status — research & prototype (November 2026).** A web dashboard and Python API are under development, and a ConvLSTM model has been trained experimentally for NDVI forecasting. The trained model is **not yet connected end-to-end to the public dashboard**. Some dashboard maps, weather values and statistics are simulated for interface development; they should not be interpreted as real forecasts or operational beekeeping advice.

## Dashboard preview

![APIculture dashboard prototype](https://github.com/user-attachments/assets/4fbeb7e0-5d50-4933-a1b2-f4c806a95878)

*Early dashboard design; appearance and available features may evolve.*

## Why APIculture?

Beekeeping depends on environmental conditions that vary over space and time. Identifying promising forage areas is not simply a matter of finding green vegetation: flowering, nectar availability, weather, accessibility and hive logistics also matter.

APIculture explores whether satellite-derived vegetation observations and forecasting can become useful inputs to those decisions. **NDVI is a vegetation-greenness indicator, not a direct measurement of flowering or nectar production.** Any future forage recommendations will need additional environmental information and validation.

## What's implemented

| Component | Current state |
| --- | --- |
| **Satellite data exploration** | NDVI imagery exported through Google Earth Engine and inspected for data-quality issues, including cloud contamination. |
| **Deep learning research** | An experimental PyTorch ConvLSTM trained to forecast spatial NDVI patterns from sequences of raster inputs, using temporal and spatial features and a validity mask. |
| **Web dashboard** | Next.js / React interface with an interactive map, date selection and summary cards. Several displayed values are currently generated for demonstration. |
| **Python API** | FastAPI service with health, date, image and raster endpoints. The raster endpoint is designed to serve locally available, date-named GeoTIFF files. |
| **Spatial hotspot analysis** | Exploratory identification of contiguous high-NDVI regions; integration with the application is in progress. |

### Technology stack

**Machine learning & geospatial:** Python · PyTorch · NumPy · Rasterio · Google Earth Engine · GeoTIFF · SciPy (research workflow)

**Backend:** FastAPI · Uvicorn

**Frontend:** Next.js · React · TypeScript · React-Leaflet · Tailwind CSS

## System architecture

```text
Satellite imagery / environmental data
                |
                v
     Preprocessing & quality checks
                |
                v
   Experimental ConvLSTM forecasting
                |
                v
  Forecast rasters & spatial analysis
                |
       [integration in progress]
                |
                v
          FastAPI service
                |
                v
      Next.js interactive dashboard
```

This diagram describes the **target workflow**, not a fully deployed inference pipeline. At present, the dashboard can render demonstration data independently of the trained model, and the backend exposes separate endpoints for locally stored raster files.

### Model approach

The research prototype uses a **Convolutional Long Short-Term Memory network (ConvLSTM)** to learn temporal changes while retaining spatial structure. The current experiments use approximately 30-day observation windows and six input channels covering NDVI, cyclical date features, geographic coordinates and a validity mask.

The model is still experimental: prediction quality, generalisation and suitability for ecological decision-making require further evaluation. No production-level accuracy claim is made here.

## Run locally

**Prerequisites:** Node.js and npm, Python 3, and a Python environment capable of installing the dependencies below.

Clone the repository:

```bash
git clone https://github.com/Bica-plus-equals/APIculture.git
cd APIculture
npm install
python -m venv .venv
```

Activate the environment:

```bash
# macOS / Linux
source .venv/bin/activate

# Windows PowerShell
.venv\Scripts\Activate.ps1
```

Install backend dependencies:

```bash
python -m pip install -r model/requirements.txt
```

Start the API in one terminal (with the virtual environment active):

```bash
npm run dev:backend
```

Start the dashboard in another:

```bash
npm run dev
```

- Dashboard: **http://localhost:3000**
- API documentation: **http://localhost:8000/docs**
- Health check: **http://localhost:8000/health**

**Data note:** The `/api/raster?date=YYYY-MM-DD` endpoint currently looks for `data/GEE Data/NDVI_YYYY-MM-DD.tif`. Those files need to exist locally for a corresponding raster request to succeed. The dashboard's own demonstration visuals do not establish that a real forecast has been generated.

## Roadmap

- [x] Create a dashboard prototype with map and date-selection UI
- [x] Build initial FastAPI endpoints
- [x] Explore and preprocess satellite vegetation imagery
- [x] Train an initial ConvLSTM NDVI forecasting model
- [ ] Refactor research code into a reproducible inference pipeline
- [ ] Connect model forecasts and hotspot outputs to the dashboard
- [ ] Evaluate forecasting performance and document results
- [ ] Add forecast caching / storage and robust data handling
- [ ] Incorporate additional environmental factors and assess ecological usefulness
- [ ] Validate recommendations against relevant field or beekeeping evidence

## Development notes

The project started with a satellite-data and dashboard proof of concept in August 2026. Work in November 2026 has focused on training a spatial forecasting model and converting the research workflow into reusable application code.

### Data exploration

Initial inspection highlighted quality issues in the satellite inputs, including areas affected by cloud cover.

![Satellite data-quality inspection](https://github.com/user-attachments/assets/d34bd211-a635-4338-b363-2da1faeb5b14)

## Scope and limitations

APIculture is an **independent exploratory project**, not a commercial forecasting service. Vegetation greenness does not, on its own, indicate nectar yield, pollinator suitability or optimal hive locations. Dashboard placeholder metrics are illustrative, and model outputs have not been established as decision-grade predictions.

The codebase is evolving as the data processing, modelling and web application components are brought together.

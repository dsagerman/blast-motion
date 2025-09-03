# Blast Motion Analytics Dashboard

A comprehensive Streamlit dashboard for analyzing baseball and softball swing data from the Blast Motion API.

## Features

- **Team Overview**: View team-wide performance metrics and rankings
- **Player Details**: Deep dive into individual player swing analysis
- **Analytics**: Correlation analysis and statistical insights
- **Data Explorer**: Raw data exploration and export capabilities
- **Interactive Visualizations**: Plotly charts for comprehensive data visualization

## Setup

### Prerequisites

- Python 3.8+
- Blast Motion API credentials

### Installation

1. Clone the repository:
```bash
git clone <your-repo-url>
cd blastmotion
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up environment variables:
```bash
cp .env.example .env
# Edit .env with your Blast Motion API credentials
```

### Environment Variables

Create a `.env` file with your Blast Motion API credentials:

```env
BLAST_USERNAME=your_username_here
BLAST_PASSWORD=your_password_here
BLAST_API_BASE_URL=https://api.blastconnect.com
```

## Usage

1. Start the Streamlit app:
```bash
streamlit run app.py
```

2. Open your browser to `http://localhost:8501`

3. Configure the date range and load team data from the sidebar

4. Explore the different tabs:
   - **Team Overview**: See team performance and top performers
   - **Player Details**: Analyze individual player swing data
   - **Analytics**: View correlations and statistical analysis
   - **Data Explorer**: Export and explore raw data

## API Integration

This dashboard integrates with the Blast Motion API to fetch:

- **Team Insights**: Player averages and performance metrics
- **Individual Insights**: Detailed swing-by-swing data

### Available Metrics

The dashboard displays various swing metrics including:
- Attack Angle (Bat Path Angle)
- Time to Contact
- Swing Speed
- Plane Score
- Connection Score
- Rotation Score
- And many more...

## Deployment

### Digital Ocean App Platform

1. Connect your GitHub repository to Digital Ocean App Platform

2. Configure the app with:
   - **Build Command**: `pip install -r requirements.txt`
   - **Run Command**: `streamlit run app.py --server.port $PORT --server.address 0.0.0.0`
   - **Environment Variables**: Set `BLAST_USERNAME` and `BLAST_PASSWORD`

3. Deploy the application

### Environment Variables for Production

Set these environment variables in your deployment platform:
- `BLAST_USERNAME`: Your Blast Motion API username
- `BLAST_PASSWORD`: Your Blast Motion API password
- `BLAST_API_BASE_URL`: API base URL (default: https://api.blastconnect.com)

## Project Structure

```
blastmotion/
├── app.py                 # Main Streamlit application
├── blast_api.py          # Blast Motion API client
├── data_utils.py         # Data processing and visualization utilities
├── config.py             # Configuration settings
├── requirements.txt      # Python dependencies
├── .env.example         # Environment variables template
├── .gitignore           # Git ignore file
└── README.md            # This file
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Test thoroughly
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues related to:
- **Blast Motion API**: Contact Blast Motion support
- **This Dashboard**: Create an issue in this repository

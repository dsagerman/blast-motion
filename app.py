import streamlit as st
import pandas as pd
from datetime import datetime, timedelta
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots

from blast_api import BlastMotionAPI
from data_utils import BlastDataProcessor
from config import BLAST_USERNAME, BLAST_PASSWORD

# Page configuration
st.set_page_config(
    page_title="Blast Motion Dashboard",
    page_icon="⚾",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS for better styling
st.markdown("""
<style>
    .main-header {
        font-size: 3rem;
        font-weight: bold;
        text-align: center;
        color: #1f77b4;
        margin-bottom: 2rem;
    }
    .metric-card {
        background-color: #f0f2f6;
        padding: 1rem;
        border-radius: 0.5rem;
        border-left: 4px solid #1f77b4;
    }
    .stSelectbox > div > div {
        background-color: white;
    }
</style>
""", unsafe_allow_html=True)

def main():
    # Header
    st.markdown('<h1 class="main-header">⚾ Blast Motion Analytics Dashboard</h1>', unsafe_allow_html=True)
    
    # Initialize session state
    if 'api_client' not in st.session_state:
        st.session_state.api_client = BlastMotionAPI()
    if 'team_data' not in st.session_state:
        st.session_state.team_data = None
    if 'individual_data' not in st.session_state:
        st.session_state.individual_data = None
    
    # Sidebar for controls
    with st.sidebar:
        st.header("🔧 Dashboard Controls")
        
        # Authentication status
        if BLAST_USERNAME and BLAST_PASSWORD:
            st.success("✅ API credentials configured")
        else:
            st.error("❌ Please set BLAST_USERNAME and BLAST_PASSWORD environment variables")
            st.stop()
        
        # Date range selection
        st.subheader("📅 Date Range")
        default_end = datetime.now()
        default_start = default_end - timedelta(days=30)
        
        col1, col2 = st.columns(2)
        with col1:
            start_date = st.date_input("Start Date", value=default_start)
        with col2:
            end_date = st.date_input("End Date", value=default_end)
        
        # Academy ID (optional)
        academy_id = st.text_input("Academy ID (Optional)", placeholder="Leave empty for all academies")
        
        # Load data button
        if st.button("🔄 Load Team Data", type="primary"):
            with st.spinner("Loading team data..."):
                st.session_state.team_data = st.session_state.api_client.get_all_team_data(
                    start_date=start_date.strftime('%Y-%m-%d'),
                    end_date=end_date.strftime('%Y-%m-%d'),
                    academy_id=academy_id if academy_id else None
                )
                st.success(f"Loaded data for {len(st.session_state.team_data)} players")
    
    # Main content area
    if st.session_state.team_data is None:
        st.info("👈 Please configure the date range and load team data from the sidebar to begin.")
        return
    
    # Convert to DataFrame
    team_df = BlastDataProcessor.team_data_to_dataframe(st.session_state.team_data)
    
    if team_df.empty:
        st.warning("No data found for the selected date range.")
        return
    
    # Main dashboard tabs
    tab1, tab2, tab3, tab4 = st.tabs(["📊 Team Overview", "👤 Player Details", "📈 Analytics", "🔍 Data Explorer"])
    
    with tab1:
        st.header("Team Overview")
        
        # Key metrics
        col1, col2, col3, col4 = st.columns(4)
        
        with col1:
            total_players = len(team_df)
            st.metric("Total Players", total_players)
        
        with col2:
            total_swings = team_df['total_actions'].sum()
            st.metric("Total Swings", f"{total_swings:,}")
        
        with col3:
            avg_swings = team_df['total_actions'].mean()
            st.metric("Avg Swings/Player", f"{avg_swings:.1f}")
        
        with col4:
            players_with_data = len(team_df[team_df['has_actions'] == True])
            st.metric("Players with Data", players_with_data)
        
        # Top performers table
        st.subheader("🏆 Top Performers")
        
        # Get available metrics
        metric_columns = BlastDataProcessor.get_metric_columns(team_df)
        
        if metric_columns:
            # Create a selector for metrics
            metric_names = [col.replace('_value', '') for col in metric_columns]
            selected_metric = st.selectbox("Select Metric to Rank By:", metric_names)
            
            if selected_metric:
                # Filter and sort data
                metric_col = f"{selected_metric}_value"
                display_name_col = f"{selected_metric}_display_name"
                
                # Get display name
                display_name = team_df[display_name_col].iloc[0] if not team_df.empty else selected_metric
                
                # Create ranking table
                ranking_df = team_df[team_df[metric_col].notna()].copy()
                ranking_df[metric_col] = pd.to_numeric(ranking_df[metric_col], errors='coerce')
                ranking_df = ranking_df.dropna(subset=[metric_col])
                ranking_df = ranking_df.sort_values(metric_col, ascending=False)
                
                # Display top 10
                top_10 = ranking_df.head(10)[['name', metric_col, 'total_actions']].copy()
                top_10.columns = ['Player', display_name, 'Total Swings']
                
                st.dataframe(top_10, use_container_width=True)
                
                # Create visualization
                fig = BlastDataProcessor.create_team_summary_chart(ranking_df, selected_metric)
                st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("No metric data available for the selected date range.")
    
    with tab2:
        st.header("Player Details")
        
        # Player selection
        player_names = team_df['name'].tolist()
        selected_player = st.selectbox("Select Player:", player_names)
        
        if selected_player:
            player_data = team_df[team_df['name'] == selected_player].iloc[0]
            
            # Player info
            col1, col2 = st.columns([2, 1])
            
            with col1:
                st.subheader(f"👤 {selected_player}")
                
                # Player details
                details_col1, details_col2 = st.columns(2)
                
                with details_col1:
                    st.write(f"**Email:** {player_data.get('email', 'N/A')}")
                    st.write(f"**Total Swings:** {player_data.get('total_actions', 0):,}")
                    st.write(f"**Jersey Number:** {player_data.get('jersey_number', 'N/A')}")
                
                with details_col2:
                    handedness_map = {0: 'Right', 1: 'Left', 2: 'Both'}
                    handedness = handedness_map.get(player_data.get('handedness'), 'Unknown')
                    st.write(f"**Handedness:** {handedness}")
                    st.write(f"**Position:** {player_data.get('position', 'N/A')}")
                    st.write(f"**Has Actions:** {'Yes' if player_data.get('has_actions') else 'No'}")
            
            with col2:
                # Load individual data button
                if st.button("📊 Load Individual Data", key=f"load_{player_data['id']}"):
                    with st.spinner("Loading individual swing data..."):
                        st.session_state.individual_data = st.session_state.api_client.get_individual_insights(
                            user_id=player_data['id'],
                            start_date=start_date.strftime('%Y-%m-%d'),
                            end_date=end_date.strftime('%Y-%m-%d'),
                            academy_id=academy_id if academy_id else None,
                            per_page=100
                        )
                        st.success("Individual data loaded!")
            
            # Display individual data if available
            if st.session_state.individual_data and st.session_state.individual_data.get('success'):
                individual_df = BlastDataProcessor.individual_data_to_dataframe(
                    st.session_state.individual_data.get('data', {}).get('data', [])
                )
                
                if not individual_df.empty:
                    st.subheader("📈 Swing Analysis")
                    
                    # Get available metrics for this player
                    individual_metrics = BlastDataProcessor.get_metric_columns(individual_df)
                    
                    if individual_metrics:
                        # Metric selection
                        individual_metric_names = [col.replace('_value', '') for col in individual_metrics]
                        selected_individual_metric = st.selectbox(
                            "Select Metric for Analysis:", 
                            individual_metric_names,
                            key="individual_metric"
                        )
                        
                        if selected_individual_metric:
                            # Create trend chart
                            trend_fig = BlastDataProcessor.create_individual_trend_chart(
                                individual_df, selected_individual_metric
                            )
                            st.plotly_chart(trend_fig, use_container_width=True)
                            
                            # Summary statistics
                            stats = BlastDataProcessor.get_metric_summary_stats(
                                individual_df, selected_individual_metric
                            )
                            
                            if stats:
                                st.subheader("📊 Summary Statistics")
                                
                                stat_col1, stat_col2, stat_col3, stat_col4 = st.columns(4)
                                
                                with stat_col1:
                                    st.metric("Count", stats['count'])
                                    st.metric("Mean", f"{stats['mean']:.2f}")
                                
                                with stat_col2:
                                    st.metric("Median", f"{stats['median']:.2f}")
                                    st.metric("Std Dev", f"{stats['std']:.2f}")
                                
                                with stat_col3:
                                    st.metric("Min", f"{stats['min']:.2f}")
                                    st.metric("Max", f"{stats['max']:.2f}")
                                
                                with stat_col4:
                                    st.metric("Q25", f"{stats['q25']:.2f}")
                                    st.metric("Q75", f"{stats['q75']:.2f}")
                            
                            # Distribution chart
                            dist_fig = BlastDataProcessor.create_metric_distribution_chart(
                                individual_df, selected_individual_metric
                            )
                            st.plotly_chart(dist_fig, use_container_width=True)
                    else:
                        st.info("No metric data available for this player.")
                else:
                    st.info("No individual swing data found for this player.")
    
    with tab3:
        st.header("Analytics")
        
        if st.session_state.individual_data and st.session_state.individual_data.get('success'):
            individual_df = BlastDataProcessor.individual_data_to_dataframe(
                st.session_state.individual_data.get('data', {}).get('data', [])
            )
            
            if not individual_df.empty:
                # Correlation analysis
                st.subheader("🔗 Metric Correlations")
                
                individual_metrics = BlastDataProcessor.get_metric_columns(individual_df)
                if len(individual_metrics) > 1:
                    # Select metrics for correlation
                    metric_names = [col.replace('_value', '') for col in individual_metrics]
                    selected_metrics = st.multiselect(
                        "Select metrics for correlation analysis:",
                        metric_names,
                        default=metric_names[:5] if len(metric_names) >= 5 else metric_names
                    )
                    
                    if len(selected_metrics) > 1:
                        corr_fig = BlastDataProcessor.create_correlation_matrix(individual_df, selected_metrics)
                        st.plotly_chart(corr_fig, use_container_width=True)
                    else:
                        st.info("Please select at least 2 metrics for correlation analysis.")
                else:
                    st.info("Need at least 2 metrics for correlation analysis.")
            else:
                st.info("Load individual player data to see analytics.")
        else:
            st.info("Load individual player data to see analytics.")
    
    with tab4:
        st.header("Data Explorer")
        
        # Team data explorer
        st.subheader("Team Data")
        st.dataframe(team_df, use_container_width=True)
        
        # Individual data explorer
        if st.session_state.individual_data and st.session_state.individual_data.get('success'):
            individual_df = BlastDataProcessor.individual_data_to_dataframe(
                st.session_state.individual_data.get('data', {}).get('data', [])
            )
            
            if not individual_df.empty:
                st.subheader("Individual Swing Data")
                st.dataframe(individual_df, use_container_width=True)
                
                # Download buttons
                col1, col2 = st.columns(2)
                
                with col1:
                    csv_team = team_df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Team Data (CSV)",
                        data=csv_team,
                        file_name=f"blast_team_data_{start_date}_{end_date}.csv",
                        mime="text/csv"
                    )
                
                with col2:
                    csv_individual = individual_df.to_csv(index=False)
                    st.download_button(
                        label="📥 Download Individual Data (CSV)",
                        data=csv_individual,
                        file_name=f"blast_individual_data_{selected_player}_{start_date}_{end_date}.csv",
                        mime="text/csv"
                    )

if __name__ == "__main__":
    main()

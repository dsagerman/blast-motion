import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
from typing import Dict, List, Optional, Any
import streamlit as st

class BlastDataProcessor:
    """Utility class for processing and visualizing Blast Motion data"""
    
    @staticmethod
    def team_data_to_dataframe(team_data: List[Dict]) -> pd.DataFrame:
        """Convert team insights data to pandas DataFrame"""
        if not team_data:
            return pd.DataFrame()
            
        processed_data = []
        
        for player in team_data:
            player_info = {
                'id': player.get('id'),
                'blast_user_id': player.get('blast_user_id'),
                'external_id': player.get('external_id'),
                'email': player.get('email'),
                'name': player.get('name'),
                'first_name': player.get('first_name'),
                'last_name': player.get('last_name'),
                'handedness': player.get('handedness'),
                'jersey_number': player.get('jersey_number'),
                'position': player.get('position'),
                'total_actions': player.get('total_actions', 0),
                'total_actions_extended': player.get('total_actions_extended', 0),
                'has_actions': player.get('has_actions', False),
                'pcr_situation': player.get('pcr_situation', False)
            }
            
            # Extract metrics from averages
            averages = player.get('averages', {})
            for metric_name, metric_data in averages.items():
                if isinstance(metric_data, dict):
                    player_info[f"{metric_name}_value"] = metric_data.get('value')
                    player_info[f"{metric_name}_display_value"] = metric_data.get('display_value')
                    player_info[f"{metric_name}_unit"] = metric_data.get('unit')
                    player_info[f"{metric_name}_display_name"] = metric_data.get('display_name')
            
            processed_data.append(player_info)
        
        return pd.DataFrame(processed_data)
    
    @staticmethod
    def individual_data_to_dataframe(individual_data: List[Dict]) -> pd.DataFrame:
        """Convert individual insights data to pandas DataFrame"""
        if not individual_data:
            return pd.DataFrame()
            
        processed_data = []
        
        for action in individual_data:
            action_info = {
                'id': action.get('id'),
                'blast_id': action.get('blast_id'),
                'academy_id': action.get('academy_id'),
                'has_video': action.get('has_video', False),
                'video_id': action.get('video_id'),
                'handedness': action.get('handedness'),
                'sport_id': action.get('sport_id'),
                'created_at_date': action.get('created_at', {}).get('date'),
                'created_at_time': action.get('created_at', {}).get('time')
            }
            
            # Extract equipment info
            equipment = action.get('equipment', {})
            action_info.update({
                'equipment_id': equipment.get('id'),
                'equipment_name': equipment.get('name'),
                'equipment_nick_name': equipment.get('nick_name')
            })
            
            # Extract metrics
            metrics = action.get('metrics', {})
            for metric_name, metric_data in metrics.items():
                if isinstance(metric_data, dict):
                    action_info[f"{metric_name}_value"] = metric_data.get('value')
                    action_info[f"{metric_name}_display_value"] = metric_data.get('display_value')
                    action_info[f"{metric_name}_unit"] = metric_data.get('unit')
                    action_info[f"{metric_name}_display_name"] = metric_data.get('display_name')
            
            processed_data.append(action_info)
        
        df = pd.DataFrame(processed_data)
        
        # Convert date columns
        if not df.empty and 'created_at_date' in df.columns:
            df['created_at_datetime'] = pd.to_datetime(
                df['created_at_date'] + ' ' + df['created_at_time'], 
                errors='coerce'
            )
        
        return df
    
    @staticmethod
    def get_metric_columns(df: pd.DataFrame, metric_suffix: str = '_value') -> List[str]:
        """Get list of metric columns from DataFrame"""
        return [col for col in df.columns if col.endswith(metric_suffix)]
    
    @staticmethod
    def create_team_summary_chart(df: pd.DataFrame, metric: str) -> go.Figure:
        """Create a bar chart for team summary of a specific metric"""
        if df.empty or f"{metric}_value" not in df.columns:
            return go.Figure()
        
        # Filter out players with no data
        metric_df = df[df[f"{metric}_value"].notna()].copy()
        
        if metric_df.empty:
            return go.Figure()
        
        # Convert values to numeric
        metric_df[f"{metric}_value"] = pd.to_numeric(metric_df[f"{metric}_value"], errors='coerce')
        metric_df = metric_df.dropna(subset=[f"{metric}_value"])
        
        # Sort by metric value
        metric_df = metric_df.sort_values(f"{metric}_value", ascending=False)
        
        # Get display name
        display_name = metric_df[f"{metric}_display_name"].iloc[0] if not metric_df.empty else metric
        
        fig = px.bar(
            metric_df.head(20),  # Top 20 players
            x='name',
            y=f"{metric}_value",
            title=f"Team {display_name} Summary",
            labels={
                'name': 'Player',
                f"{metric}_value": display_name
            }
        )
        
        fig.update_layout(
            xaxis_tickangle=-45,
            height=500,
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_individual_trend_chart(df: pd.DataFrame, metric: str) -> go.Figure:
        """Create a trend chart for individual player metrics over time"""
        if df.empty or f"{metric}_value" not in df.columns or 'created_at_datetime' not in df.columns:
            return go.Figure()
        
        # Filter out actions with no data
        metric_df = df[df[f"{metric}_value"].notna()].copy()
        
        if metric_df.empty:
            return go.Figure()
        
        # Convert values to numeric
        metric_df[f"{metric}_value"] = pd.to_numeric(metric_df[f"{metric}_value"], errors='coerce')
        metric_df = metric_df.dropna(subset=[f"{metric}_value", 'created_at_datetime'])
        
        # Sort by date
        metric_df = metric_df.sort_values('created_at_datetime')
        
        # Get display name
        display_name = metric_df[f"{metric}_display_name"].iloc[0] if not metric_df.empty else metric
        
        fig = px.line(
            metric_df,
            x='created_at_datetime',
            y=f"{metric}_value",
            title=f"{display_name} Over Time",
            labels={
                'created_at_datetime': 'Date',
                f"{metric}_value": display_name
            }
        )
        
        # Add scatter points
        fig.add_scatter(
            x=metric_df['created_at_datetime'],
            y=metric_df[f"{metric}_value"],
            mode='markers',
            name='Swing Data',
            marker=dict(size=6)
        )
        
        fig.update_layout(
            height=500,
            xaxis_title="Date",
            yaxis_title=display_name
        )
        
        return fig
    
    @staticmethod
    def create_metric_distribution_chart(df: pd.DataFrame, metric: str) -> go.Figure:
        """Create a histogram showing distribution of a metric"""
        if df.empty or f"{metric}_value" not in df.columns:
            return go.Figure()
        
        # Filter out actions with no data
        metric_df = df[df[f"{metric}_value"].notna()].copy()
        
        if metric_df.empty:
            return go.Figure()
        
        # Convert values to numeric
        metric_df[f"{metric}_value"] = pd.to_numeric(metric_df[f"{metric}_value"], errors='coerce')
        metric_df = metric_df.dropna(subset=[f"{metric}_value"])
        
        # Get display name
        display_name = metric_df[f"{metric}_display_name"].iloc[0] if not metric_df.empty else metric
        
        fig = px.histogram(
            metric_df,
            x=f"{metric}_value",
            title=f"{display_name} Distribution",
            labels={
                f"{metric}_value": display_name
            },
            nbins=30
        )
        
        fig.update_layout(
            height=400,
            showlegend=False
        )
        
        return fig
    
    @staticmethod
    def create_correlation_matrix(df: pd.DataFrame, metrics: List[str]) -> go.Figure:
        """Create a correlation heatmap for selected metrics"""
        if df.empty or not metrics:
            return go.Figure()
        
        # Prepare data for correlation
        correlation_data = {}
        
        for metric in metrics:
            value_col = f"{metric}_value"
            if value_col in df.columns:
                # Convert to numeric
                numeric_values = pd.to_numeric(df[value_col], errors='coerce')
                if not numeric_values.isna().all():
                    correlation_data[metric] = numeric_values
        
        if not correlation_data:
            return go.Figure()
        
        corr_df = pd.DataFrame(correlation_data)
        correlation_matrix = corr_df.corr()
        
        fig = px.imshow(
            correlation_matrix,
            title="Metric Correlation Matrix",
            color_continuous_scale='RdBu',
            aspect='auto'
        )
        
        fig.update_layout(
            height=500
        )
        
        return fig
    
    @staticmethod
    def get_metric_summary_stats(df: pd.DataFrame, metric: str) -> Dict[str, Any]:
        """Get summary statistics for a metric"""
        if df.empty or f"{metric}_value" not in df.columns:
            return {}
        
        # Filter out actions with no data
        metric_df = df[df[f"{metric}_value"].notna()].copy()
        
        if metric_df.empty:
            return {}
        
        # Convert values to numeric
        metric_df[f"{metric}_value"] = pd.to_numeric(metric_df[f"{metric}_value"], errors='coerce')
        metric_df = metric_df.dropna(subset=[f"{metric}_value"])
        
        if metric_df.empty:
            return {}
        
        values = metric_df[f"{metric}_value"]
        
        return {
            'count': len(values),
            'mean': values.mean(),
            'median': values.median(),
            'std': values.std(),
            'min': values.min(),
            'max': values.max(),
            'q25': values.quantile(0.25),
            'q75': values.quantile(0.75)
        }

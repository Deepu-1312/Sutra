import math
import numpy as np
import pandas as pd
import h3
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from app.core.database import get_db

def run_risk_terrain_modeling(district: str = "Bengaluru City", crime_head: str = "burglary"):
    """
    Computes Risk Terrain Modeling (RTM) using ONLY environmental features (POIs).
    Strictly ZERO past-crime features are used as model predictors.
    Fits a Penalized Logistic Regression to predict crime presence (y) from POI features (X).
    Returns the risk surface and SHAP-like feature contributions for explainability.
    """
    db = get_db()
    
    # 1. Fetch POIs
    poi_df = db.execute("SELECT poi_type, lat, lon FROM pois").fetchdf()
    if poi_df.empty:
        # Generate dummy POIs if table is empty to avoid crashing the demo
        poi_types = ["ATM", "liquor_outlet", "bus_stop", "market", "vacant_land"]
        dummy_data = []
        center_lat, center_lon = 12.9716, 77.5946
        np.random.seed(42)
        for i in range(100):
            t = np.random.choice(poi_types)
            lat = center_lat + np.random.normal(0, 0.05)
            lon = center_lon + np.random.normal(0, 0.05)
            dummy_data.append({"poi_type": t, "lat": lat, "lon": lon})
        poi_df = pd.DataFrame(dummy_data)
        
    # 2. Fetch incidents for this district
    query = """
        SELECT lat, lon, fir_no
        FROM incidents
        WHERE district = ? AND crime_head = ? AND lat IS NOT NULL AND lon IS NOT NULL
    """
    crime_df = db.execute(query, [district, crime_head]).fetchdf()
    
    # Find all active hexes in the district (based on all incidents of any crime type)
    all_incidents_query = """
        SELECT lat, lon
        FROM incidents
        WHERE district = ? AND lat IS NOT NULL AND lon IS NOT NULL
    """
    all_df = db.execute(all_incidents_query, [district]).fetchdf()
    
    if all_df.empty:
        return {"risk_surface": [], "global_feature_importance": []}
        
    # Map to H3 res 8
    all_df['h3_index'] = all_df.apply(lambda r: h3.latlng_to_cell(r['lat'], r['lon'], 8), axis=1)
    unique_hexes = list(all_df['h3_index'].unique())
    
    # Target label: 1 if the hex contains the target crime, 0 otherwise
    crime_hexes = set()
    if not crime_df.empty:
        crime_df['h3_index'] = crime_df.apply(lambda r: h3.latlng_to_cell(r['lat'], r['lon'], 8), axis=1)
        crime_hexes = set(crime_df['h3_index'].unique())
        
    # Build environmental feature matrix
    poi_types = ["ATM", "liquor_outlet", "bus_stop", "market", "vacant_land"]
    
    # Group POIs by type for fast distance lookups
    poi_by_type = {t: poi_df[poi_df['poi_type'] == t][['lat', 'lon']].values for t in poi_types}
    
    def haversine_distance(lat1, lon1, lat2, lon2):
        # lat1, lon1 can be arrays
        R = 6371.0  # Earth radius in km
        dlat = np.radians(lat2 - lat1)
        dlon = np.radians(lon2 - lon1)
        a = np.sin(dlat/2)**2 + np.cos(np.radians(lat1)) * np.cos(np.radians(lat2)) * np.sin(dlon/2)**2
        c = 2 * np.arctan2(np.sqrt(a), np.sqrt(1-a))
        return R * c

    rows = []
    for h in unique_hexes:
        h_lat, h_lon = h3.cell_to_latlng(h)
        features = {"h3_index": h, "lat": h_lat, "lon": h_lon}
        
        # Calculate features: distance and density for each POI type
        for t in poi_types:
            coords = poi_by_type[t]
            if len(coords) == 0:
                features[f"dist_{t}"] = 5.0  # 5 km default max distance
                features[f"density_{t}"] = 0
                continue
                
            # Distances to all POIs of this type
            dists = haversine_distance(h_lat, h_lon, coords[:, 0], coords[:, 1])
            min_dist = np.min(dists)
            
            features[f"dist_{t}"] = float(min_dist)
            # Density: POIs within 1.5 km
            features[f"density_{t}"] = int(np.sum(dists <= 1.5))
            
        # Target label
        features["y"] = 1 if h in crime_hexes else 0
        rows.append(features)
        
    data_df = pd.DataFrame(rows)
    
    # Feature columns (strictly zero past-crime features)
    feature_cols = []
    for t in poi_types:
        feature_cols.append(f"dist_{t}")
        feature_cols.append(f"density_{t}")
        
    X = data_df[feature_cols].values
    y = data_df['y'].values
    
    # Scale features
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # Fit penalized logistic regression (L2 regularization)
    # Solve class imbalance using class_weight='balanced'
    model = LogisticRegression(penalty='l2', C=0.5, class_weight='balanced', random_state=42)
    model.fit(X_scaled, y)
    
    # Predict risk probabilities
    probs = model.predict_proba(X_scaled)[:, 1]
    
    # Compute SHAP-like contributions: w_j * (x_ij - mean_j) / std_j
    # This represents how much each feature drives this hex's risk away from the mean
    coefs = model.coef_[0]
    intercept = model.intercept_[0]
    
    risk_surface = []
    for i, h in enumerate(unique_hexes):
        hex_row = data_df.iloc[i]
        
        # Calculate individual feature contributions
        contributions = {}
        for idx, col in enumerate(feature_cols):
            # Normalized value of feature
            x_norm = X_scaled[i, idx]
            weight = coefs[idx]
            contrib = weight * x_norm
            
            # Format display name
            # e.g., dist_ATM -> ATM Proximity; density_liquor_outlet -> Liquor Outlet Density
            parts = col.split('_')
            feat_name = " ".join([p.capitalize() for p in parts[1:]]) + " " + parts[0].capitalize()
            contributions[feat_name] = round(float(contrib), 4)
            
        # Sort contributions by absolute value to find main drivers
        sorted_contrib = sorted(contributions.items(), key=lambda item: abs(item[1]), reverse=True)
        top_factors = []
        for name, val in sorted_contrib[:3]:
            sign = "+" if val >= 0 else ""
            top_factors.append(f"{name} ({sign}{val:.2f})")
            
        boundary = h3.cell_to_boundary(h)
        boundary_lonlat = [[pt[1], pt[0]] for pt in boundary]
        boundary_lonlat.append(boundary_lonlat[0])

        risk_surface.append({
            "h3_index": h,
            "lat": hex_row["lat"],
            "lon": hex_row["lon"],
            "boundary": boundary_lonlat,
            "risk_score": round(float(probs[i]), 4),
            "top_drivers": top_factors,
            "raw_contributions": contributions
        })
        
    # Sort risk surface by risk score descending
    risk_surface.sort(key=lambda x: x["risk_score"], reverse=True)
    
    # Global feature importances
    global_importance = []
    for idx, col in enumerate(feature_cols):
        parts = col.split('_')
        feat_name = " ".join([p.capitalize() for p in parts[1:]]) + " " + parts[0].capitalize()
        global_importance.append({
            "feature": feat_name,
            "importance": round(float(abs(coefs[idx])), 4),
            "coefficient": round(float(coefs[idx]), 4)
        })
    global_importance.sort(key=lambda x: x["importance"], reverse=True)
    
    return {
        "risk_surface": risk_surface[:200],  # Return top 200 hexes
        "global_feature_importance": global_importance
    }
